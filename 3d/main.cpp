// WhaleGirl 3D stage 2: transparent SDL3/OpenGL shell + a skinned low-poly
// glTF placeholder.  No engine, no VRM runtime, no Qt.

#define WIN32_LEAN_AND_MEAN
#include <SDL3/SDL.h>
#include <GL/gl.h>

#include "model.h"
#include "dynamics.h"
#include "scene_json.h"
#include "core/resource.h"
#include "core/runtime.h"
#include "core/orbit_camera.h"
#include "render_device.h"
#include "platform.h"
#include "pet_shell.h"
#include "shell_ui.h"
#include "emotion_bus.h"
#include "sprite.h"
#include "content_manifest.h"
#include "renderer.h"
#include "inspect_overlay.h"
#include "perf_stats.h"
#include "animation_controller.h"
#include "anim_state_table.h"
#include "card_queue.h"
#include "core/math.h"
#include "scene.h"
#include "fx.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <memory>
#include <sstream>
#include <string>
#include <vector>

static FILE* gLogFile = nullptr;

static std::string animationStateForCard(const std::string& card) {
    std::string id = card;
    for (char& c : id) {
        if (c == '/') c = '_';
    }
    return id;
}

static void applyBaseClipDecision(const AnimationController::Decision& decision,
                                 Model& model) {
    if (decision.stateId != "idle" && decision.stateId != "walk") return;
    if (decision.clip.empty() || model.clipName() == decision.clip) return;
    if (model.setClip(decision.clip)) {
        SDL_Log("anim base: %s (source=%s)", decision.clip.c_str(),
                decision.source.empty() ? "default" : decision.source.c_str());
    } else {
        SDL_Log("anim base rejected: %s", decision.clip.c_str());
    }
}

static bool isBaseAnimationState(const std::string& id) {
    return id == "idle" || id == "walk";
}

static bool requestCardState(AnimationController& animation,
                             const std::string& state,
                             const std::string& source,
                             float ttlMs,
                             std::string& error) {
    if (!animation.request(state, source, -1, ttlMs, &error)) return false;
    const auto decision = animation.update(0.0f);
    return decision.stateId == state;
}

static std::string moduleLogPath() {
    wchar_t modulePath[MAX_PATH];
    DWORD length = GetModuleFileNameW(nullptr, modulePath, MAX_PATH);
    if (length == 0 || length >= MAX_PATH) return std::string();
    std::wstring wide(modulePath, length);
    const size_t slash = wide.find_last_of(L"\\/");
    if (slash == std::wstring::npos) return std::string();
    wide.erase(slash + 1);
    wide += L"whale3d.log";

    int utf8Length = WideCharToMultiByte(CP_UTF8, 0, wide.c_str(), -1, nullptr, 0, nullptr, nullptr);
    if (utf8Length <= 0) return std::string();
    std::string path(static_cast<size_t>(utf8Length - 1), '\0');
    WideCharToMultiByte(CP_UTF8, 0, wide.c_str(), -1, path.data(), utf8Length, nullptr, nullptr);
    return path;
}

static void fileLog(void*, int, SDL_LogPriority, const char* message) {
    if (!gLogFile || !message) return;
    std::fputs(message, gLogFile);
    std::fputc('\n', gLogFile);
    std::fflush(gLogFile);
}

static void initLog() {
    const char* overridePath = std::getenv("WHALE3D_LOG");
    const bool append = !(overridePath && *overridePath);
    std::string path = (overridePath && *overridePath) ? overridePath : moduleLogPath();
    if (path.empty()) return;
    gLogFile = std::fopen(path.c_str(), append ? "a" : "w");
    if (!gLogFile) return;
    if (append) {
        SYSTEMTIME st{};
        GetLocalTime(&st);
        std::fprintf(gLogFile,
                     "\n=== 鲸鱼娘 session %04u-%02u-%02u %02u:%02u:%02u pid=%lu ===\n",
                     st.wYear, st.wMonth, st.wDay, st.wHour, st.wMinute,
                     st.wSecond, static_cast<unsigned long>(GetCurrentProcessId()));
        std::fflush(gLogFile);
    }
    SDL_SetLogOutputFunction(fileLog, nullptr);
    SDL_Log("Log: %s (append=%d)", path.c_str(), append ? 1 : 0);
}

static bool hasPrefix(const char* value, const char* prefix) {
    return value && std::strncmp(value, prefix, std::strlen(prefix)) == 0;
}

// Accept both "--fixed-dt=0.016667" and "--fixed-dt=1/60".
static double parseSeconds(const char* value) {
    if (!value || !*value) return 0.0;
    const char* slash = std::strchr(value, '/');
    if (!slash) return std::strtod(value, nullptr);
    const std::string numerator(value, static_cast<size_t>(slash - value));
    const double denom = std::strtod(slash + 1, nullptr);
    if (denom <= 0.0) return 0.0;
    return std::strtod(numerator.c_str(), nullptr) / denom;
}

// v3.3 decouple step 1: camera math now lives in core/math.h. The local
// column-major copy that used to sit here was byte-identical in layout, so
// only the names change at call sites.
using wg::Mat4;
using wg::matLookAt;
using wg::matMultiply;
using wg::matPerspective;


// v3.3 decouple step 5: the window shape, the single-instance guard and the
// card overlay's click pass-through moved to platform.h/.cpp. What stays here
// is assembly and the frame loop.

// Step 27: one place decides where an asset lives. Relative paths are tried
// against the working directory first, then against the executable's base.
static bool fileExists(const std::string& p) {
    std::ifstream f(p, std::ios::binary);
    return static_cast<bool>(f);
}

// E3 assembly contract: nodes live in the scene by name, so every later edit
// looks the node up instead of carrying a reference that can outlive it.
static SceneNode& requireNode(Scene& scene, const char* name) {
    SceneNode* node = scene.find(name);
    if (!node) {
        SDL_Log("Scene: missing node '%s'", name);
        std::abort();
    }
    return *node;
}

static std::string resolveAssetPath(const std::string& base, const std::string& rel) {
    std::string out = rel;
    if (rel.empty()) return out;
    if (!(rel[0] == '/' || (rel.size() > 1 && rel[1] == ':'))) {
        if (!fileExists(rel)) {
            const std::string joined = base + rel;
            if (fileExists(joined)) out = joined;
        }
    }
    // One spelling per file: the resource manager keys on this string, so
    // "a/b.wgm" and "a\\b.wgm" must not become two cached copies of one model.
    for (char& c : out) {
        if (c == '/') c = '\\';
    }
    return out;
}

int main(int argc, char** argv) {
    if (argc >= 2 && std::strcmp(argv[1], "--relaunch") == 0) {
        return runRelaunchHelper(argc, argv);
    }

    bool headless = false;
    bool noRender = false;
    bool inspect = false;
    int headlessFrames = 60;
    bool fxDemo = false;
    bool pickTest = false;
    float pickX = 0.0f, pickY = 0.0f;
    // Headless gaze probe: the same values the cursor tracker would produce,
    // applied every frame so the pose envelope can settle before the capture.
    bool gazeTest = false;
    float gazeTestX = 0.0f, gazeTestY = 0.0f, gazeTestW = 0.0f;
    bool projectTest = false;
    std::string projectJointName = "Head";
    double durationSeconds = 0.0;
    double fixedDt = 1.0 / 60.0;
    bool orthoView = false;
    float orthoHeight = 1.15f;
    float lightDir[3] = {-0.45f, 0.75f, 0.65f};
    bool lightGiven = false;
    std::string modelArg;
    std::string node2Arg;
    std::string form2Arg;
    float form2Scale = 0.72f;
    float form2Y = 0.0f;
    std::string summaryPath;
    std::string shotPath;
    std::string cookPath;
    std::vector<std::pair<std::string, float>> morphOverrides;
    // Scripted phoneme track for QA: --viseme-track=aa:0.8@0,ou:0.6@300,...
    // The engine has no opinion about time; the consumer hands over key frames.
    struct VisemeKey { std::string name; float weight; float tMs; };
    std::vector<VisemeKey> visemeTrack;
    const char* visemeKinds[] = {"aa", "ih", "ou", "ee", "oh"};
    float camArgs[6] = {0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f};
    bool camGiven = false;
    for (int i = 1; i < argc; ++i) {
        const char* arg = argv[i];
        if (std::strcmp(arg, "--headless") == 0) {
            headless = true;
        } else if (std::strcmp(arg, "--no-render") == 0) {
            noRender = true;
        } else if (std::strcmp(arg, "--fx-demo") == 0) {
        fxDemo = true;
    } else if (hasPrefix(arg, "--pick-test=")) {
        std::sscanf(arg + std::strlen("--pick-test="), "%f,%f",
                    &pickX, &pickY);
        pickTest = true;
    } else if (hasPrefix(arg, "--gaze-test=")) {
        if (std::sscanf(arg + std::strlen("--gaze-test="), "%f,%f,%f",
                        &gazeTestX, &gazeTestY, &gazeTestW) == 3) {
            gazeTest = true;
        }
    } else if (hasPrefix(arg, "--project-test=")) {
        projectJointName = arg + std::strlen("--project-test=");
        projectTest = true;
    } else if (std::strcmp(arg, "--inspect") == 0) {
            inspect = true;
        } else if (hasPrefix(arg, "--frames=")) {
            const int parsed = std::atoi(arg + std::strlen("--frames="));
            if (parsed > 0) headlessFrames = parsed;
        } else if (hasPrefix(arg, "--duration=")) {
            durationSeconds = parseSeconds(arg + std::strlen("--duration="));
        } else if (hasPrefix(arg, "--fixed-dt=")) {
            const double parsed = parseSeconds(arg + std::strlen("--fixed-dt="));
            if (parsed > 0.0 && parsed <= 0.1) fixedDt = parsed;
        } else if (std::strcmp(arg, "--ortho") == 0) {
            // Camera projection switch from the CLI, so the engine feature is
            // reachable without a rebuild.
            orthoView = true;
        } else if (hasPrefix(arg, "--ortho-height=")) {
            const double parsed = parseSeconds(arg + std::strlen("--ortho-height="));
            if (parsed > 0.0 && parsed <= 12.0) orthoHeight = static_cast<float>(parsed);
        } else if (hasPrefix(arg, "--light=")) {
            float x = 0.0f, y = 0.0f, z = 0.0f;
            if (std::sscanf(arg + std::strlen("--light="), "%f,%f,%f", &x, &y, &z) == 3) {
                lightDir[0] = x;
                lightDir[1] = y;
                lightDir[2] = z;
                lightGiven = true;
            }
        } else if (hasPrefix(arg, "--summary=")) {
            summaryPath = arg + std::strlen("--summary=");
        } else if (hasPrefix(arg, "--shot=")) {
            // v3.3 decouple gate: dump the last headless frame as binary PPM
            // so two builds can be compared pixel for pixel at the same
            // --fixed-dt phase. Test-only; no effect in the visible path.
            shotPath = arg + std::strlen("--shot=");
        } else if (hasPrefix(arg, "--morph=")) {
            // Repeatable: --morph=aa:1.0, for headless shape inspection. Applied
            // right before each draw so the face pipeline cannot overwrite it.
            const char* spec = arg + std::strlen("--morph=");
            const char* colon = std::strchr(spec, ':');
            if (colon && colon != spec) {
                morphOverrides.emplace_back(std::string(spec, colon - spec),
                                            static_cast<float>(std::atof(colon + 1)));
            }
        } else if (hasPrefix(arg, "--viseme-track=")) {
            // name:weight@ms, comma separated. Sorted here so callers do not
            // have to care about order; times are milliseconds of sim time.
            const char* spec = arg + std::strlen("--viseme-track=");
            std::stringstream ss(spec);
            std::string item;
            while (std::getline(ss, item, ',')) {
                const char* colon = std::strchr(item.c_str(), ':');
                const char* at = std::strchr(item.c_str(), '@');
                if (!colon || !at || colon >= at) continue;
                const std::string name(item.c_str(), colon - item.c_str());
                const float w = static_cast<float>(
                    std::atof(colon + 1));
                const float t = static_cast<float>(std::atof(at + 1));
                visemeTrack.push_back({name, std::clamp(w, 0.0f, 1.0f), t});
            }
            std::sort(visemeTrack.begin(), visemeTrack.end(),
                      [](const VisemeKey& a, const VisemeKey& b) {
                          return a.tMs < b.tMs;
                      });
        } else if (hasPrefix(arg, "--camera=")) {
            if (std::sscanf(arg + std::strlen("--camera="), "%f,%f,%f,%f,%f,%f",
                            &camArgs[0], &camArgs[1], &camArgs[2],
                            &camArgs[3], &camArgs[4], &camArgs[5]) == 6) {
                camGiven = true;
            }
        } else if (hasPrefix(arg, "--cook=")) {
            // Step 12: cook the loaded model into a .wgm and exit. Only the
            // capture is opt-in; normal runs never pay for it.
            cookPath = arg + std::strlen("--cook=");
        } else if (hasPrefix(arg, "--node2=")) {
            // v3.3 decouple step 6 acceptance: a second scene node with its
            // own Model and transform. Absent by default, so shipping behavior
            // stays one character.
            node2Arg = arg + std::strlen("--node2=");
        } else if (hasPrefix(arg, "--form2=")) {
            // v3.3.2 dual-form lab: second body, hidden until a form packet
            // asks for it. Not used by production installers yet.
            form2Arg = arg + std::strlen("--form2=");
        } else if (hasPrefix(arg, "--form2-scale=")) {
            const double parsed = parseSeconds(arg + std::strlen("--form2-scale="));
            if (parsed > 0.1 && parsed <= 3.0) form2Scale = static_cast<float>(parsed);
        } else if (hasPrefix(arg, "--form2-y=")) {
            const double parsed = parseSeconds(arg + std::strlen("--form2-y="));
            if (parsed >= -2.0 && parsed <= 2.0) form2Y = static_cast<float>(parsed);
        } else if (arg[0] != '-') {
            modelArg = arg;
        }
    }

    if (noRender) headless = true;

    // One desktop pet per user session. Without this guard a second direct
    // launch can create another window/tray icon and race the UDP emotion
    // socket (which intentionally enables address reuse). Headless runs are
    // deliberately exempt so CI can run while the desktop pet is open.
    Platform platform;
    PetShell shell;
    // QA escape hatch: a soak or install-test copy can hold the mutex while a
    // build needs one windowed run. Set WHALE3D_MULTI_INSTANCE=1 for that case;
    // normal launches still go through the guard.
    const bool multiInstance = std::getenv("WHALE3D_MULTI_INSTANCE") != nullptr;
    if (!headless && !multiInstance && !shell.claimInstance()) {
        // Same silent exit as before: an already-running pet keeps the mutex.
        return 0;
    }

    initLog();
    if (!SDL_Init(noRender ? 0 : SDL_INIT_VIDEO)) {
        SDL_Log("SDL_Init failed: %s", SDL_GetError());
        return 1;
    }
    std::string base = "";
    if (const char* raw = SDL_GetBasePath()) {
        // SDL3 caches this string internally and frees it in SDL_QuitFilesystem;
        // calling SDL_free here corrupts the heap and crashes SDL_Quit on exit.
        base = raw;
    }
    bool contentFound = false;
    std::string contentError;
    if (!content_manifest::validate(base, contentFound, contentError)) {
        SDL_Log("Content manifest: FAIL (%s)", contentError.c_str());
        SDL_Quit();
        return 1;
    }
    if (contentFound) {
        SDL_Log("Content manifest: verified package hashes");
    } else {
        SDL_Log("Content manifest: absent; legacy asset paths");
    }
    PerfStats perf(headless);
    GLRenderer passRenderer;
    if (std::getenv("WHALE3D_KEEP_AWAKE")) platform.keepAwake(true);

    // CI runners have no usable OpenGL driver (windows-latest exposes GDI
    // Generic 1.1). This path still exercises the fixed-dt loop and stats
    // contract; the GPU render path is covered by the local 60/600-frame run.
    if (noRender) {
        for (int i = 0; i < headlessFrames; ++i) {
            perf.beginFrame();
            perf.endFrame();
        }
        perf.writeSummary("headless-cpu",
                          summaryPath.empty() ? nullptr : summaryPath.c_str());
        SDL_Log("headless done frames=%d gl_error=0x0 center_alpha=0 render=0 summary=%s",
                headlessFrames, summaryPath.empty() ? "-" : summaryPath.c_str());
        SDL_Quit();
        return 0;
    }

    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_GL_SetAttribute(SDL_GL_DOUBLEBUFFER, 1);
    SDL_GL_SetAttribute(SDL_GL_DEPTH_SIZE, 24);
    SDL_GL_SetAttribute(SDL_GL_ALPHA_SIZE, 8);
    SDL_GL_SetAttribute(SDL_GL_MULTISAMPLEBUFFERS, 1);
    SDL_GL_SetAttribute(SDL_GL_MULTISAMPLESAMPLES, 4);

    // v3.3 decouple step 5: the desktop-pet window shape is data now, not a
    // flag expression baked into main. Step 6 dropped the local size pair as
    // well: the window size lives in WindowDesc's defaults, and every render
    // decision reads the drawable size back from SDL instead of a constant.
    WindowDesc mainDesc;
    mainDesc.title = "鲸鱼娘";
    mainDesc.transparent = true;
    mainDesc.borderless = true;
    mainDesc.topmost = true;
    mainDesc.noFocus = true;
    mainDesc.hidden = headless;

    SDL_Window* win = platform.createWindow(mainDesc);
    if (!win) {
        SDL_Log("SDL_CreateWindow failed: %s", SDL_GetError());
        SDL_Quit();
        return 1;
    }

    if (!headless) {
        platform.placeBottomRight(win, 80, 30);
    }

    SDL_GLContext ctx = SDL_GL_CreateContext(win);
    if (!ctx) {
        SDL_Log("SDL_GL_CreateContext failed: %s", SDL_GetError());
        SDL_DestroyWindow(win);
        SDL_Quit();
        return 1;
    }
    SDL_GL_MakeCurrent(win, ctx);
    SDL_GL_SetSwapInterval(0);
    // v3.3 decouple step 4b: the main window context owns this device. The
    // card overlay gets its own instance; the two contexts are not shared.
    RenderDevice mainDev;
    if (!mainDev.init()) {
        SDL_Log("main RenderDevice init failed");
    }
    mainDev.readBuffer(GL_BACK);
    // Camera-facing 2D effects. Drawn after the hit-mask readback so hearts
    // can never turn into clickable window regions.
    FxSystem fx;
    if (!fx.init(mainDev)) {
        SDL_Log("fx system init failed; continuing without particles");
    }

    const char* renderer = mainDev.getString(GL_RENDERER);
    const char* version = mainDev.getString(GL_VERSION);
    SDL_Log("GL renderer: %s", renderer ? renderer : "?");
    SDL_Log("GL version : %s", version ? version : "?");

    // Step 26.1: the product is cooked-only. There is no glTF fallback and
    // loader_gltf.cpp is not part of this build; cook lives in whale3d-cook.exe.
    std::string modelPath = resolveAssetPath(base, modelArg.empty() ? std::string("assets/models/whale_girl.wgm") : modelArg);
    if (!cookPath.empty()) {
        SDL_Log("Cook moved: use whale3d-cook.exe (this build has no glTF parser)");
        SDL_GL_DestroyContext(ctx);
        SDL_DestroyWindow(win);
        SDL_Quit();
        return 1;
    }
    std::vector<ResourceHandle<Model>> sceneHandles;
    ResourceManager<Model> modelRes([](const std::string& path, std::string& err) {
        auto m = std::make_unique<Model>();
        if (!m->loadCookedAsset(path)) {
            err = m->error();
            return std::unique_ptr<Model>();
        }
        return m;
    });
    Model modelStorage;
    if (!modelStorage.loadCookedAsset(modelPath)) {
        SDL_Log("Cooked load failed (%s): %s", modelPath.c_str(),
                modelStorage.error().c_str());
        SDL_GL_DestroyContext(ctx);
        SDL_DestroyWindow(win);
        SDL_Quit();
        return 1;
    }
    // Hand the startup model to the manager so every instance has one owner;
    // `model` stays a reference, so the rest of the file is untouched.
    auto hMain = modelRes.Adopt(modelPath, std::make_unique<Model>(std::move(modelStorage)));
    Model& model = *modelRes.Get(hMain);
    if (lightGiven) model.setLightDir(lightDir[0], lightDir[1], lightDir[2]);
    SDL_Log("Model loaded: %s (%d triangles, %d joints, %d morph targets, %d animations)",
            modelPath.c_str(), model.triangleCount(), model.jointCount(),
            model.morphTargetCount(), model.animationCount());
    SDL_Log("Spring bones: %d chains, vrm=%d",
            model.springCount(), model.usesVrm() ? 1 : 0);

    if (!cookPath.empty()) {
        const bool ok = model.saveCooked(cookPath);
        SDL_Log("Cook %s: %s", cookPath.c_str(), ok ? "ok" : model.error().c_str());
        model.shutdown();
        SDL_GL_DestroyContext(ctx);
        SDL_DestroyWindow(win);
        SDL_Quit();
        return ok ? 0 : 1;
    }

    if (const char* animator = std::getenv("WHALE3D_ANIMATOR")) {
        if (!model.setAnimator(animator)) {
            SDL_Log("Animator '%s' not available; keeping %s", animator, model.animatorName());
        }
    }
    if (const char* clip = std::getenv("WHALE3D_CLIP")) {
        if (!model.setClip(clip)) {
            SDL_Log("Clip '%s' not available; keeping %s", clip, model.clipName());
        }
    }
    if (const char* face = std::getenv("WHALE3D_FACE")) {
        if (!model.setFace(face)) {
            SDL_Log("Face '%s' not available; keeping auto", face);
        }
    }
    SDL_Log("Animator: %s; clip: %s; face: %s",
            model.animatorName(), model.clipName(), model.faceName());

    // v3.3 decouple gate: deterministic emotion / speaking injection so the
    // two face-arbitration branches can be compared headless at a fixed
    // --fixed-dt phase. Test-only; normal launches never set these.
    if (const char* raw = std::getenv("WHALE3D_TEST_EMOTION")) {
        std::string spec(raw);
        float intensity = 1.0f;
        const size_t colon = spec.find(':');
        if (colon != std::string::npos) {
            intensity = static_cast<float>(std::atof(spec.c_str() + colon + 1));
            spec = spec.substr(0, colon);
        }
        if (model.applyEmotion(spec, intensity, 40.0f, 40.0f)) {
            SDL_Log("Test emotion: %s @ %.2f", spec.c_str(), intensity);
        } else {
            SDL_Log("Test emotion '%s' rejected", spec.c_str());
        }
    }
    if (const char* raw = std::getenv("WHALE3D_TEST_SPEAKING")) {
        const float level = static_cast<float>(std::atof(raw));
        model.setSpeaking(true, level > 0.0f ? level : 1.0f);
        SDL_Log("Test speaking: level %.2f", level);
    }

    // v3.3 decouple step 6: one scene owns the camera and the node list; the
    // render loops only ask for node->worldMatrix() and camera.viewProjection.
    // Model manager and `sceneHandles` are declared above, before the startup
    // model, so every model instance dies after the scene that points at them.
    Scene scene;
    if (orthoView) {
        scene.camera().projectionType = ProjectionType::Orthographic;
        scene.camera().orthoHeight = orthoHeight;
    }
    scene.addNode("whale", &model);
    std::unique_ptr<Model> model2;
    std::unique_ptr<Model> formModel;
    SceneNode* formNode = nullptr;
    if (!node2Arg.empty()) {
        const bool sceneJson = node2Arg.size() > 5 &&
            node2Arg.compare(node2Arg.size() - 5, 5, ".json") == 0;
        if (sceneJson) {
            // Step 25.2: scene.json drives the node list. Object 0 is whatever
            // the CLI already loaded; every further object gets its own Model,
            // transform and material slot, straight from the file.
            SceneDesc desc;
            if (!loadSceneJson(node2Arg, desc)) {
                SDL_Log("Scene: %s", desc.error.c_str());
            } else {
                for (size_t i = 0; i < desc.objects.size(); ++i) {
                    const SceneObject& o = desc.objects[i];
                    if (i == 0) {
                        // Object 0 is the CLI-loaded model; its transform still
                        // comes from scene.json so the file is the single source.
                        SceneNode& mainNode = requireNode(scene, "whale");
                        mainNode.transform().position =
                            wg::vec3(o.translation[0], o.translation[1], o.translation[2]);
                        const float h0 = o.rotationY * 3.14159265f / 180.0f * 0.5f;
                        mainNode.transform().rotation =
                            wg::Quat{0.0f, std::sin(h0), 0.0f, std::cos(h0)};
                        mainNode.transform().scale = wg::vec3(o.scale, o.scale, o.scale);
                        SDL_Log("Scene: %s (main) t=(%.2f,%.2f,%.2f) yaw=%.1f",
                                o.name.c_str(), o.translation[0], o.translation[1],
                                o.translation[2], o.rotationY);
                        continue;
                    }
                    // scene.json paths are relative to the asset base, so the
                    // same file works from the repo root and from a package.
                    std::string objPath = resolveAssetPath(base, o.model);
                    auto h = modelRes.Acquire(objPath);
                    if (!h.valid()) {
                        SDL_Log("Scene: %s load failed: %s", o.name.c_str(),
                                modelRes.error().c_str());
                        continue;
                    }
                    Model* m = modelRes.Get(h);
                    sceneHandles.push_back(h);
                    if (lightGiven) m->setLightDir(lightDir[0], lightDir[1], lightDir[2]);
                    m->setClip("idle");
                    m->setFace("auto");
                    m->setTint(o.color[0], o.color[1], o.color[2], o.color[3]);
                    if (o.material >= 0) m->setMaterialOverride(o.material);
                    SceneNode& n = scene.addNode(o.name, m);
                    n.transform().position =
                        wg::vec3(o.translation[0], o.translation[1], o.translation[2]);
                    const float half = o.rotationY * 3.14159265f / 180.0f * 0.5f;
                    n.transform().rotation =
                        wg::Quat{0.0f, std::sin(half), 0.0f, std::cos(half)};
                    n.transform().scale = wg::vec3(o.scale, o.scale, o.scale);
                    SDL_Log("Scene: %s from scene.json t=(%.2f,%.2f,%.2f) yaw=%.1f",
                            o.name.c_str(), o.translation[0], o.translation[1],
                            o.translation[2], o.rotationY);
                }
            }
        } else {
            model2 = std::make_unique<Model>();
            if (!model2->loadCookedAsset(node2Arg)) {
                SDL_Log("Scene: node2 load failed: %s", model2->error().c_str());
                model2.reset();
            } else {
                model2->setClip("idle");
                model2->setFace("auto");
                scene.addNode("companion", model2.get());
                SceneNode& node2 = requireNode(scene, "companion");
                node2.transform().position = wg::vec3(-0.62f, 0.0f, -0.35f);
                const float half = 25.0f * 3.14159265f / 180.0f * 0.5f;
                node2.transform().rotation =
                    wg::Quat{0.0f, std::sin(half), 0.0f, std::cos(half)};
                node2.transform().scale = wg::vec3(0.85f, 0.85f, 0.85f);
                SDL_Log("Scene: node2 ready %s (%d triangles, %d joints)",
                        node2Arg.c_str(), model2->triangleCount(), model2->jointCount());
            }
        }
    }
    if (!form2Arg.empty()) {
        formModel = std::make_unique<Model>();
        if (!formModel->loadCookedAsset(form2Arg)) {
            SDL_Log("Form: second body load failed: %s", formModel->error().c_str());
            formModel.reset();
        } else {
            if (lightGiven) formModel->setLightDir(lightDir[0], lightDir[1], lightDir[2]);
            formModel->setClip("idle");
            formModel->setFace("auto");
            SceneNode& n = scene.addNode("form_chibi", formModel.get());
            n.transform().position = wg::vec3(0.0f, form2Y, 0.0f);
            n.transform().scale = wg::vec3(form2Scale, form2Scale, form2Scale);
            n.setVisible(false);
            formNode = &n;
            SDL_Log("Form: second body ready %s (%.2fx, y=%.2f, %d triangles, %d joints)",
                    form2Arg.c_str(), form2Scale, form2Y,
                    formModel->triangleCount(), formModel->jointCount());
        }
    }
    SDL_Log("Scene: %d nodes", scene.nodeCount());

    // Dynamic-engine consumer: the body core is a screen-space soft body that
    // follows the drag target and turns clicks/window motion into squash and
    // inertia. The chains stay unused for this asset because whale_girl.wgm
    // has no tail bone; its hair/skirt already run through the VRM springs.
    SceneNode& whaleNode = requireNode(scene, "whale");
    const wg::Vec3 whaleBasePosition = whaleNode.transform().position;
    const wg::Vec3 whaleBaseScale = whaleNode.transform().scale;
    DynamicsSpec dynamicsSpec;
    dynamicsSpec.bodyRadius = 0.55f;
    dynamicsSpec.targetFollow = 14.0f;
    dynamicsSpec.buoyancy = 7.0f;
    dynamicsSpec.linearDrag = 4.5f;
    dynamicsSpec.squashStiffness = 55.0f;
    dynamicsSpec.squashDamping = 9.5f;
    dynamicsSpec.squashMin = 0.93f;
    dynamicsSpec.squashMax = 1.07f;
    dynamicsSpec.impulseSquash = 0.30f;
    dynamicsSpec.pointerRadius = 0.55f;
    dynamicsSpec.pointerForce = 10.0f;
    dynamicsSpec.boundsStiffness = 35.0f;
    dynamicsSpec.boundsMargin = 0.03f;
    DynamicsBody dynamics(dynamicsSpec);
    // World-space bounds around the authored root. The character is roughly
    // 1.7 units tall; ±0.22 keeps the offset visible without letting her drift
    // half out of frame. The motion target below is allowed to overshoot these
    // bounds so a fast flick actually compresses the edge spring.
    dynamics.setBounds(-0.22f, -0.18f, 0.22f, 0.18f);
    // Accumulate window displacement instead of using one frame's delta. A
    // slow drag then builds a real offset and can reach the edge spring; when
    // the window stops, the 0.90 leak returns the target to the centre.
    struct DragTarget {
        float x = 0.0f;
        float y = 0.0f;
        void push(float motionX, float motionY) {
            x = std::clamp(x * 0.90f - motionX * 0.004f, -0.34f, 0.34f);
            y = std::clamp(y * 0.90f + motionY * 0.004f, -0.27f, 0.27f);
        }
    };
    DragTarget dragTarget;
    const bool dynamicsOn = std::getenv("WHALE3D_DYNAMICS") == nullptr ||
                            std::strcmp(std::getenv("WHALE3D_DYNAMICS"), "0") != 0;
    const bool testDynamics = std::getenv("WHALE3D_TEST_DYNAMICS") != nullptr;
    const bool testBounds = std::getenv("WHALE3D_TEST_BOUNDS") != nullptr;
    const bool testDrag = std::getenv("WHALE3D_TEST_DRAG") != nullptr;
    dynamics.setEnabled(dynamicsOn);
    SDL_Log("Dynamics: %s bodyRadius=%.2f bounds=%.2f",
            dynamicsOn ? "on" : "off", dynamicsSpec.bodyRadius, 0.22f);

    if (headless) {
        mainDev.enable(GL_DEPTH_TEST);
        mainDev.enable(GL_BLEND);
        mainDev.blendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
        // Same framing as before this refactor (the QA camera is deliberately
        // off the visible orbit); it now lives in the scene's Camera instead of
        // a local eye/center/up triple.
        scene.camera().eye = wg::vec3(0.55f, 1.15f, 4.5f);
        scene.camera().center = wg::vec3(0.0f, 1.0f, 0.0f);
        scene.camera().up = wg::vec3(0.0f, 1.0f, 0.0f);
        if (camGiven) {
            scene.camera().eye = wg::vec3(camArgs[0], camArgs[1], camArgs[2]);
            scene.camera().center = wg::vec3(camArgs[3], camArgs[4], camArgs[5]);
        }
        // The QA head framing used to exist only in the interactive loop, which
        // made every headless capture a full-body shot. Same numbers, applied
        // here so a screenshot can actually judge the face.
        if (std::getenv("WHALE3D_CAM_HEAD") && !camGiven) {
            scene.camera().eye = wg::vec3(0.0f, 1.32f, 0.90f);
            scene.camera().center = wg::vec3(0.0f, 1.28f, 0.0f);
            scene.camera().up = wg::vec3(0.0f, 1.0f, 0.0f);
        }
        int pw = 0, ph = 0;
        SDL_GetWindowSizeInPixels(win, &pw, &ph);
        if (pw <= 0 || ph <= 0) {
            SDL_Log("headless: invalid drawable %dx%d", pw, ph);
            model.shutdown();
            if (model2) model2->shutdown();
            if (formModel) formModel->shutdown();
            SDL_GL_DestroyContext(ctx);
            SDL_DestroyWindow(win);
            SDL_Quit();
            return 1;
        }
        std::vector<unsigned char> pixels(static_cast<size_t>(pw) * ph * 4, 0);
        while (mainDev.getError() != GL_NO_ERROR) {}

        int rendered = 0;
        GLenum lastError = GL_NO_ERROR;
        // Stage A: the frame loop no longer invents its own time. Runtime turns
        // one frame into N fixed steps; simTime is what the renderers sample.
        Runtime runtime = Runtime::withStep(fixedDt);
        double simTime = 0.0;
        for (int i = 0; i < headlessFrames; ++i) {
            perf.beginFrame();
            // Feed exactly one step worth of time: the headless path has no
            // wall clock, and `--fixed-dt=0.016667` is not bit-identical to
            // 1/60, so passing it through would drop the first frame's step.
            runtime.tick(runtime.stepSeconds(), [&](double h, const InputState&) {
                simTime += h;
            });
            const float t = static_cast<float>(simTime);
            if (testDrag) {
                // Synthetic 6 px/frame leftward window drag: the accumulated
                // target must leave the bounds and pull the body to the edge.
                dragTarget.push(-6.0f, 0.0f);
                dynamics.setTarget(dragTarget.x, dragTarget.y);
            }
            if (testBounds && i == 0) {
                // Target deliberately outside setBounds(): the body must stop
                // at the edge while the target keeps pulling past it.
                dynamics.setTarget(-0.34f, 0.26f);
            }
            if (testDynamics && i == headlessFrames - 2) {
                dynamics.applyImpulse(0.0f, 0.0f, 0.90f);
            }
            if (dynamicsOn) {
                dynamics.update(static_cast<float>(fixedDt));
                const DynamicsBodyState body = dynamics.state();
                whaleNode.transform().position =
                    wg::vec3(whaleBasePosition.x + body.x,
                             whaleBasePosition.y + body.y,
                             whaleBasePosition.z);
                whaleNode.transform().scale =
                    wg::vec3(whaleBaseScale.x * body.scaleX,
                             whaleBaseScale.y * body.scaleY,
                             whaleBaseScale.z * body.scaleX);
            }
            if (gazeTest) {
                // Applied before updateWorld/update so the pose envelope sees
                // the target this frame; a one-shot call before the loop would
                // only move the head for a few frames and then settle back.
                model.applyGazeLean(gazeTestX, gazeTestY, gazeTestW, 0.0f, 0.0f, 0.0f);
                if (formModel) {
                    formModel->applyGazeLean(gazeTestX, gazeTestY, gazeTestW,
                                             0.0f, 0.0f, 0.0f);
                }
            }
            scene.updateWorld();
            {
                PerfStats::Timer timer(perf, perf.current().updateUs);
                for (SceneNode* node : scene.drawList()) {
                    node->renderer()->update(t);
                }
            }
            // Applied every frame: the face pipeline writes the morph weights
            // during update(), so a one-shot apply before the loop is always
            // overwritten. This is the only place a QA shape survives.
            for (const auto& mo : morphOverrides) {
                model.setMorph(mo.first.c_str(), mo.second);
            }
            if (!visemeTrack.empty()) {
                const float tMs = t * 1000.0f;
                for (const char* k : visemeKinds) {
                    model.clearMorph(k);
                }
                if (tMs <= visemeTrack.front().tMs) {
                    model.setMorph(visemeTrack.front().name.c_str(),
                                   visemeTrack.front().weight);
                } else if (tMs >= visemeTrack.back().tMs) {
                    model.setMorph(visemeTrack.back().name.c_str(),
                                   visemeTrack.back().weight);
                } else {
                    for (size_t k = 0; k + 1 < visemeTrack.size(); ++k) {
                        const VisemeKey& a = visemeTrack[k];
                        const VisemeKey& b = visemeTrack[k + 1];
                        if (tMs < a.tMs || tMs > b.tMs) continue;
                        const float span = std::max(1.0f, b.tMs - a.tMs);
                        const float f = std::clamp((tMs - a.tMs) / span, 0.0f, 1.0f);
                        model.setMorph(a.name.c_str(), a.weight * (1.0f - f));
                        model.setMorph(b.name.c_str(), b.weight * f);
                        break;
                    }
                }
            }
            perf.setContext(model.clipName(), model.faceName(), "");
            const Mat4 viewProj = scene.camera().viewProjection(
                static_cast<float>(pw) / static_cast<float>(ph));
            mainDev.viewport(0, 0, pw, ph);
            mainDev.clear(0.0f, 0.0f, 0.0f, 0.0f);
            {
                PerfStats::Timer timer(perf, perf.current().renderUs);
                for (SceneNode* node : scene.drawList()) {
                    node->renderer()->draw(viewProj.m, node->worldMatrix().m);
                }
            }
            if (pickTest && i == 2) {
                Model::JointHit hit;
                if (model.pickJoint(pickX, pickY, hit)) {
                    std::fprintf(stderr, "pick: %s index=%d dist=%.3f\n",
                                 hit.name, hit.index, hit.distance);
                } else {
                    std::fprintf(stderr, "pick: miss (%.2f, %.2f)\n", pickX, pickY);
                }
            }
            if (projectTest && i == 2) {
                float nx = 0.0f, ny = 0.0f, nz = 0.0f;
                if (model.projectJoint(projectJointName.c_str(), nx, ny, &nz)) {
                    const int px = static_cast<int>((nx * 0.5f + 0.5f) * pw);
                    const int py = static_cast<int>((0.5f - ny * 0.5f) * ph);
                    std::fprintf(stderr,
                                 "project: %s ndc=(%.4f,%.4f,%.4f) px=(%d,%d)\n",
                                 projectJointName.c_str(), nx, ny, nz, px, py);
                } else {
                    std::fprintf(stderr, "project: miss %s\n",
                                 projectJointName.c_str());
                }
            }
            if (fxDemo) {
                if (i == 1) fx.spawnBurst(0.0f, 1.66f, 0.02f, FxSystem::Heart, 6);
                fx.update(static_cast<float>(fixedDt));
                fx.draw(mainDev, viewProj, scene.camera().eye,
                        scene.camera().center, scene.camera().up);
            }
            mainDev.readBuffer(GL_BACK);
            {
                PerfStats::Timer timer(perf, perf.current().readbackUs);
                mainDev.readPixels(0, 0, pw, ph, GL_RGBA, GL_UNSIGNED_BYTE,
                             pixels.data());
            }
            lastError = mainDev.getError();
            SDL_GL_SwapWindow(win);
            perf.endFrame();
            ++rendered;
        }
        perf.writeSummary("headless", summaryPath.empty() ? nullptr : summaryPath.c_str());
        if (!shotPath.empty()) {
            if (FILE* f = std::fopen(shotPath.c_str(), "wb")) {
                std::fprintf(f, "P6\n%d %d\n255\n", pw, ph);
                std::vector<unsigned char> row((size_t)pw * 3);
                for (int y = ph - 1; y >= 0; --y) {  // GL origin is bottom-left
                    const unsigned char* src =
                        pixels.data() + (size_t)y * (size_t)pw * 4;
                    for (int x = 0; x < pw; ++x) {
                        row[(size_t)x * 3 + 0] = src[(size_t)x * 4 + 0];
                        row[(size_t)x * 3 + 1] = src[(size_t)x * 4 + 1];
                        row[(size_t)x * 3 + 2] = src[(size_t)x * 4 + 2];
                    }
                    std::fwrite(row.data(), 1, row.size(), f);
                }
                std::fclose(f);
                SDL_Log("shot: %s (%dx%d)", shotPath.c_str(), pw, ph);
            } else {
                SDL_Log("shot: cannot open %s", shotPath.c_str());
            }
        }
        const int cx = pw / 2;
        const int cy = ph / 2;
        const unsigned char centerAlpha =
            pixels[(static_cast<size_t>(ph - 1 - cy) * pw + cx) * 4 + 3];
        SDL_Log("headless done frames=%d gl_error=0x%x center_alpha=%u render=1 summary=%s",
                rendered, static_cast<unsigned>(lastError), centerAlpha,
                summaryPath.empty() ? "-" : summaryPath.c_str());
        {
            const DynamicsBodyState body = dynamics.state();
            SDL_Log("Dynamics state: on=%d target=(%.4f,%.4f) x=%.4f y=%.4f "
                    "squash=%.4f scale=(%.4f,%.4f)",
                    dynamicsOn ? 1 : 0, dynamics.targetX(), dynamics.targetY(),
                    body.x, body.y, body.squash,
                    body.scaleX, body.scaleY);
        }

        model.shutdown();
        if (model2) model2->shutdown();
        if (formModel) formModel->shutdown();
        SDL_GL_DestroyContext(ctx);
        SDL_DestroyWindow(win);
        SDL_Quit();
        return lastError == GL_NO_ERROR ? 0 : 1;
    }

    AnimationController animation;
    std::string animationError;
    bool animationReady = animation.loadJson(kAnimStatesJson, animationError);
    if (animationReady) {
        const std::string initialClip = std::string(model.clipName()) == "walk" ? "walk" : "idle";
        if (!animation.start(initialClip, animationError)) {
            SDL_Log("AnimationController start failed: %s", animationError.c_str());
            animationReady = false;
        } else {
            animation.update(0.0f);
            SDL_Log("AnimationController ready: default=%s active=%s states=json",
                    animation.defaultId().c_str(), animation.activeId().c_str());
        }
    } else {
        SDL_Log("AnimationController unavailable: %s; direct clip fallback",
                animationError.c_str());
    }
    std::string lastModelClip = model.clipName();
    CardQueue cardQueue;
    int lastCardDropped = 0;
    std::vector<EmotionBus::Frame> emotionFrames;
    // Bus-driven viseme. Lives until the next packet with a `viseme` key
    // replaces it, so a client can hold one shape without streaming.
    std::string liveViseme;
    float liveVisemeWeight = 1.0f;

    EmotionBus emotionBus;
    int emotionPort = 47832;
    if (const char* rawPort = std::getenv("WHALE3D_EMOTION_PORT")) {
        const int parsed = std::atoi(rawPort);
        if (parsed > 0 && parsed <= 65535) emotionPort = parsed;
    }
    if (emotionBus.start(emotionPort)) {
        SDL_Log("Emotion bus: udp://127.0.0.1:%d", emotionPort);
    } else {
        SDL_Log("Emotion bus unavailable on 127.0.0.1:%d", emotionPort);
    }

    ShellUi ui;
    std::vector<unsigned char> hitMask;
    int hitW = 0, hitH = 0;
    if (!ui.init(win, &model, base + "assets/ui/pet.ico", base)) {
        SDL_Log("Tray/settings unavailable; continuing without ShellUi");
    }
    InspectOverlay inspectOverlay;
    bool inspectReady = false;
    if (inspect) {
        HWND mainHwnd = static_cast<HWND>(platform.nativeWindowHandle(win));
        if (mainHwnd && inspectOverlay.init(mainHwnd)) {
            inspectReady = true;
            SDL_Log("Inspector: --inspect overlay ready");
        } else {
            SDL_Log("Inspector: --inspect overlay unavailable");
        }
    }
    ui.setHitTest([&](int clientX, int clientY) {
        int ww = 0, wh = 0;
        SDL_GetWindowSize(win, &ww, &wh);
        if (ww <= 0 || wh <= 0) return true;
        if (clientX < 0 || clientY < 0 || clientX >= ww || clientY >= wh) return false;
        if (hitW <= 0 || hitH <= 0 || hitMask.empty()) return true;
        const int mx = std::clamp(clientX * hitW / ww, 0, hitW - 1);
        const int my = std::clamp(clientY * hitH / wh, 0, hitH - 1);
        const int imageY = hitH - 1 - my;
        const unsigned char alpha = hitMask[(static_cast<size_t>(imageY) * hitW + mx) * 4 + 3];
        return alpha > 16;
    });

    // The 2D card sprite is a separate screen-space layer. Dev builds can
    // point at the repository's root assets if the exe sits in `3d/`; packaged
    // builds resolve `assets/2d_bridge` next to the exe.
    SpriteLayer sprite;
    std::string spriteBase = base;
    {
        std::ifstream localManifest(spriteBase + "assets/2d_bridge/manifest.json");
        if (!localManifest.good()) {
            const std::string parentBase = base + "../";
            std::ifstream parentManifest(parentBase + "assets/2d_bridge/manifest.json");
            if (parentManifest.good()) spriteBase = parentBase;
        }
    }
    SDL_Window* overlayWin = nullptr;
    SDL_GLContext overlayCtx = nullptr;
    RenderDevice overlayDev;
    bool spriteOverlay = false;
    bool spriteReady = false;
    if (!std::getenv("WHALE3D_NO_SPRITE")) {
        // A separate topmost OpenGL window owns the card.  The main window's
        // region contains only model pixels, so a click on the card reaches
        // the desktop/window below instead of being eaten by HTTRANSPARENT.
        WindowDesc overlayDesc;
        overlayDesc.width = mainDesc.width;
        overlayDesc.height = mainDesc.height;
        overlayDesc.title = "鲸鱼娘卡面";
        overlayDesc.transparent = true;
        overlayDesc.borderless = true;
        overlayDesc.topmost = true;
        overlayDesc.noFocus = true;
        overlayDesc.utility = true;
        overlayDesc.hidden = true;
        int mainX = 0, mainY = 0;
        SDL_GetWindowPosition(win, &mainX, &mainY);
        overlayWin = platform.createWindow(overlayDesc);
        if (overlayWin) {
            SDL_SetWindowPosition(overlayWin, mainX, mainY);
            SDL_SetWindowAlwaysOnTop(overlayWin, true);
            shell.attachClickThrough(overlayWin);
            overlayCtx = SDL_GL_CreateContext(overlayWin);
            if (overlayCtx) {
                SDL_GL_MakeCurrent(overlayWin, overlayCtx);
                SDL_GL_SetSwapInterval(0);
                if (!overlayDev.init()) {
                    SDL_Log("overlay RenderDevice init failed");
                }
                spriteReady = sprite.init(spriteBase);
                if (spriteReady) {
                    spriteOverlay = true;
                    SDL_Log("Sprite layer: ready (overlay %sassets/2d_bridge)",
                            spriteBase.c_str());
                } else {
                    SDL_Log("Sprite overlay init failed: %s", sprite.error().c_str());
                    sprite.shutdown();
                }
                SDL_GL_MakeCurrent(win, ctx);
            } else {
                SDL_Log("Sprite overlay GL context failed: %s", SDL_GetError());
            }
        } else {
            SDL_Log("Sprite overlay window failed: %s", SDL_GetError());
        }
        if (!spriteReady) {
            SDL_GL_MakeCurrent(win, ctx);
            spriteReady = sprite.init(spriteBase);
            if (spriteReady) {
                SDL_Log("Sprite layer: ready (main %sassets/2d_bridge)",
                        spriteBase.c_str());
            } else {
                SDL_Log("Sprite layer unavailable: %s", sprite.error().c_str());
            }
        }

        if (spriteReady) {
            if (const char* card = std::getenv("WHALE3D_CARD")) {
                float ttlMs = 5000.0f;
                if (const char* rawTtl = std::getenv("WHALE3D_CARD_TTL")) {
                    const float parsed = static_cast<float>(std::atof(rawTtl));
                    if (parsed >= 200.0f && parsed <= 10000.0f) ttlMs = parsed;
                }
                if (sprite.showCard(card, ttlMs)) {
                    SDL_Log("Sprite forced: %s ttl=%.0fms", card, ttlMs);
                } else {
                    SDL_Log("Sprite card rejected: %s", card);
                }
            }
        }
    }

    auto handleEmotionCard = [&](const EmotionBus::Frame& emotion) {
        if (!spriteReady || emotion.card.empty() || emotion.cardTtlMs <= 0.0f) {
            return;
        }
        const std::string state = animationStateForCard(emotion.card);
        if (!animationReady || !animation.hasState(state)) {
            if (sprite.showCard(emotion.card, emotion.cardTtlMs)) {
                SDL_Log("Sprite card: %s ttl=%.0fms (unmapped)",
                        emotion.card.c_str(), emotion.cardTtlMs);
            } else {
                SDL_Log("Sprite card rejected: %s", emotion.card.c_str());
            }
            return;
        }

        const int requestPriority = animation.priorityFor(state);
        const std::string active = animation.activeId();
        const int activePriority = animation.priorityFor(active);
        const bool activeIsBase = active.empty() || isBaseAnimationState(active);
        // Same priority is allowed to replace the active item (the controller
        // already enforces interruptible semantics); only strictly lower
        // priority is held for the queue.
        const bool canPreempt = active.empty() || activeIsBase ||
                                requestPriority >= activePriority;
        if (canPreempt) {
            std::string error;
            if (requestCardState(animation, state, "emotion", emotion.cardTtlMs, error)) {
                if (sprite.showCard(emotion.card, emotion.cardTtlMs)) {
                    SDL_Log("Sprite card: %s ttl=%.0fms", emotion.card.c_str(),
                            emotion.cardTtlMs);
                    return;
                }
                SDL_Log("Sprite card rejected: %s", emotion.card.c_str());
                return;
            }
            SDL_Log("anim card request failed: %s (%s)", state.c_str(), error.c_str());
        }

        CardQueue::Request request;
        request.cardId = emotion.card;
        request.stateId = state;
        request.source = emotion.source.empty() ? "emotion" : emotion.source;
        request.priority = requestPriority;
        request.displayTtlMs = emotion.cardTtlMs;
        request.maxWaitMs = 5000.0f;
        if (cardQueue.push(request)) {
            SDL_Log("anim card queued: card=%s state=%s requested_priority=%d "
                    "active=%s active_priority=%d wait_ms=%.0f queued=%d",
                    emotion.card.c_str(), state.c_str(), requestPriority,
                    animation.activeId().c_str(), activePriority,
                    request.maxWaitMs, cardQueue.size());
        }
    };

    mainDev.enable(GL_DEPTH_TEST);
    mainDev.enable(GL_BLEND);
    mainDev.blendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);

    // QA can frame the head instead of the whole body; production never sets
    // this. A VRM0 candidate is 1.4-1.7 m tall while the whale girl art is
    // authored at roughly 2.6 m, so a body shot makes the face unjudgeable.
    const bool camHead = std::getenv("WHALE3D_CAM_HEAD") != nullptr;
    const float center[3] = { 0.0f, camHead ? 1.55f : 1.0f, 0.0f };
    const float up[3] = { 0.0f, 1.0f, 0.0f };
    // Acceptance-only camera orbit. The UI never sets this; it exists so the
    // negative-face QA can inspect front / ±30° side / speaking views instead
    // of accepting a single frontal screenshot.
    float camYaw = 0.0f;
    if (const char* camYawEnv = std::getenv("WHALE3D_CAM_YAW")) {
        camYaw = static_cast<float>(std::atof(camYawEnv)) * 3.14159265f / 180.0f;
    }
    float camRadius = camHead ? 1.45f : 4.533f;
    if (const char* r = std::getenv("WHALE3D_CAM_RADIUS")) { const float v = static_cast<float>(std::atof(r)); if (v > 0.1f) camRadius = v; }
    const float camEyeY = camHead ? 1.62f : 1.15f;
    // v3.3 decouple step 6: the orbit parameters feed the scene camera; the
    // render loop no longer keeps its own `view` matrix to pass around.
    scene.camera().eye =
        wg::vec3(camRadius * std::sin(camYaw), camEyeY, camRadius * std::cos(camYaw));
    scene.camera().center = wg::vec3(center[0], center[1], center[2]);
    scene.camera().up = wg::vec3(up[0], up[1], up[2]);

    // v3.3 plan §6 item 5: the hit mask used to be a blocking glReadPixels of
    // the whole drawable every frame, even though the window region is only
    // rebuilt every sixth frame. Two PBOs move that copy one frame late
    // instead of stalling. WHALE3D_SYNC_READBACK=1 keeps the old path so both
    // can be measured on the same binary.
    const bool asyncHitMask =
        std::getenv("WHALE3D_SYNC_READBACK") == nullptr &&
        mainDev.api().mapBufferRange != nullptr &&
        mainDev.api().unmapBuffer != nullptr;
    SDL_Log("Hit mask: %s", asyncHitMask ? "async PBO (1-frame latency)"
                                         : "synchronous readPixels");

    bool running = true;
    bool dragging = false;
    float dragStartX = 0.0f, dragStartY = 0.0f;
    int winStartX = 0, winStartY = 0;
    int lastWinX = 0, lastWinY = 0;
    SDL_GetWindowPosition(win, &lastWinX, &lastWinY);
    bool overlayShown = false;
    int overlayX = 0, overlayY = 0;
    int overlayCardX = -1, overlayCardY = -1;
    int overlayCardW = -1, overlayCardH = -1;
    Uint64 start = SDL_GetTicks();
    Uint64 lastLog = start;
    Uint64 lastInspect = 0;
    int frames = 0;
    float displayFps = 0.0f;
    Uint64 perfFreq = SDL_GetPerformanceFrequency();
    Uint64 updateTicks = 0;
    int updateFrames = 0;
    float lastT = 0.0f;

    // Fixed-step interactive clock. Same Runtime the headless path uses, so the
    // animation advances by whole steps and a slow paint no longer slows the
    // character down (or speeds it up when vsync is off).
    Runtime runtime = Runtime::withStep(fixedDt);
    uint64_t lastStepCounter = SDL_GetPerformanceCounter();

    // Cursor gaze: the pet looks at the pointer while it is over the window.
    // Emotion packets win whenever they carry their own gaze (weight > 0.05),
    // so a scripted "look away" is never overridden by a parked mouse.
    const bool cursorGazeOn = []() {
        const char* v = std::getenv("WHALE3D_CURSOR_GAZE");
        return !v || std::atoi(v) != 0;
    }();
    float emoGazeX = 0.0f, emoGazeY = 0.0f, emoGazeWeight = 0.0f;
    float emoLeanX = 0.0f, emoLeanY = 0.0f, emoLeanWeight = 0.0f;
    float cursorGazeX = 0.0f, cursorGazeY = 0.0f, cursorGazeWeight = 0.0f;
    int gazeLogFrame = 0;

    // Engine 0.76 supplies a real 3-D look-at and an IK weight envelope, so the
    // cursor can aim the head in model space and a head pat can raise the right
    // hand. WHALE3D_LOOKAT=0 / WHALE3D_WAVE=0 keep the pre-0.76 behaviour for
    // A/B; the old 2-D gaze layer stays as the fallback whenever look-at cannot
    // resolve the Head joint.
    const bool lookAtOn = []() {
        const char* v = std::getenv("WHALE3D_LOOKAT");
        return !v || std::atoi(v) != 0;
    }();
    const bool waveOn = []() {
        const char* v = std::getenv("WHALE3D_WAVE");
        return !v || std::atoi(v) != 0;
    }();
    bool lookAtWarned = false;
    float waveUntil = -1.0f;
    const Model* waveInstalledOn = nullptr;
    bool waveChainOk = false;

    // Alt+left drag orbits; the camera keeps its authored pose until the first
    // gesture, so default framing and pixel baselines stay untouched.
    OrbitCamera orbitCamera;
    bool orbitTouched = false;

    // Rig probe (WHALE3D_IK_PROBE=1): reports which name triples the engine
    // accepts as a real parent chain, so the gesture does not have to guess
    // whether "RightArm" is the bone or a mesh node left over from cook.
    struct IkProbe {
        const char* id;
        const char* root;
        const char* mid;
        const char* end;
    };
    static const IkProbe ikProbes[] = {
        {"arm", "RightArm", "RightForeArm", "RightHand"},
        {"armUpper", "RightUpperArm", "RightLowerArm", "RightHand"},
        {"shoulder", "RightShoulder", "RightArm", "RightForeArm"},
        {"armL", "LeftArm", "LeftForeArm", "LeftHand"},
        {"legR", "RightUpLeg", "RightLeg", "RightFoot"},
        // Q body (28cj) is authored in Blender and keeps dot names.
        {"q_arm", "UpperArm.R", "ForeArm.R", "Hand.R"},
        {"q_armL", "UpperArm.L", "ForeArm.L", "Hand.L"},
        {"q_arm_underscore", "UpperArm_R", "ForeArm_R", "Hand_R"},
    };
    const bool ikProbeOn = std::getenv("WHALE3D_IK_PROBE") != nullptr;
    int ikProbeFrame = 0;
    const auto probeBody = [](Model* body, const char* tag) {
        if (!body) return;
        for (const IkProbe& p : ikProbes) {
            float px = 0.0f, py = 0.0f, pz = 0.0f;
            const std::string id = std::string("probe_") + tag + "_" + p.id;
            const bool ok = body->setTwoBoneIK(id, p.root, p.mid, p.end,
                                               0.0f, 1.0f, 0.0f, 0.01f);
            const bool rootPos = body->jointPosition(p.root, px, py, pz);
            SDL_Log("IK probe %s/%s: chain=%d rootPos=%d (%.3f,%.3f,%.3f)",
                    tag, p.id, ok, rootPos, px, py, pz);
            body->clearTwoBoneIK(id);
        }
        float hx = 0.0f, hy = 0.0f;
        const bool headProj = body->projectJoint("Head", hx, hy);
        SDL_Log("IK probe %s: lookat-head=%d (%.3f,%.3f)", tag, headProj, hx, hy);
    };
    while (running && !ui.quitRequested()) {
        const Uint64 frameStart = SDL_GetTicks();
        if (durationSeconds > 0.0 &&
            static_cast<double>(SDL_GetTicks() - start) >= durationSeconds * 1000.0) {
            break;
        }
        static bool perfWarmed = false;
        if (!perfWarmed && SDL_GetTicks() - start >= 5000) {
            perf.resetSamples();
            perfWarmed = true;
        }
        perf.beginFrame();
        passRenderer.beginFrame();
        {
            const uint64_t nowCounter = SDL_GetPerformanceCounter();
            const double frameDt =
                static_cast<double>(nowCounter - lastStepCounter) / static_cast<double>(perfFreq);
            lastStepCounter = nowCounter;
            runtime.startFrame();
            runtime.tick(frameDt, [](double, const InputState&) {});
        }
        SDL_Event ev;
        while (SDL_PollEvent(&ev)) {
            if (ev.type == SDL_EVENT_QUIT) {
                running = false;
            } else if (ev.type == SDL_EVENT_KEY_DOWN) {
                if (ev.key.key == SDLK_ESCAPE) {
                    running = false;
                } else if (ev.key.key == SDLK_W) {
                    const std::string target = std::string(model.clipName()) == "walk" ? "idle" : "walk";
                    std::string error;
                    if (animationReady &&
                        animation.request(target, "key", -1, -1.0f, &error)) {
                        const auto decision = animation.update(0.0f);
                        applyBaseClipDecision(decision, model);
                        SDL_Log("anim request: base=%s active=%s clip=%s",
                                target.c_str(), animation.activeId().c_str(),
                                model.clipName());
                    } else {
                        if (animationReady) {
                            SDL_Log("anim base request failed: %s", error.c_str());
                        }
                        model.nextClip();
                        SDL_Log("clip fallback: %s", model.clipName());
                    }
                } else if (ev.key.key == SDLK_O) {
                    const bool toOzz = !model.usesOzz();
                    if (model.setAnimator(toOzz ? "ozz" : "self")) {
                        SDL_Log("animator: %s", model.animatorName());
                    } else {
                        SDL_Log("ozz animator unavailable");
                    }
                } else if (ev.key.key == SDLK_E) {
                    model.toggleSmile();
                    SDL_Log("face: %s", model.faceName());
                } else if (ev.key.key == SDLK_B) {
                    float keyTime = static_cast<float>(SDL_GetTicks() - start) / 1000.0f;
                    model.triggerBlink(keyTime);
                    SDL_Log("face: %s", model.faceName());
                }
            } else if (ev.type == SDL_EVENT_MOUSE_BUTTON_DOWN) {
                if (ev.button.button == SDL_BUTTON_RIGHT) {
                    ui.showTrayMenu();
                } else if (ev.button.button == SDL_BUTTON_LEFT) {
                    dragging = true;
                    SDL_GetGlobalMouseState(&dragStartX, &dragStartY);
                    SDL_GetWindowPosition(win, &winStartX, &winStartY);
                    SDL_CaptureMouse(true);
                    int ww = 0, wh = 0;
                    SDL_GetWindowSize(win, &ww, &wh);
                    const float nx = ww > 0
                        ? (ev.button.x / static_cast<float>(ww) - 0.5f) * 2.0f : 0.0f;
                    const float ny = wh > 0
                        ? (0.5f - ev.button.y / static_cast<float>(wh)) * 2.0f : 0.0f;
                    if (dynamicsOn) {
                        dynamics.applyImpulse(nx * 0.25f, ny * 0.25f, 0.75f);
                    }
                    // Part feedback: the engine only says which bone was hit;
                    // the host decides that a head pat gets hearts.
                    Model::JointHit hit;
                    if (fx.ready() && model.pickJoint(nx, ny, hit)) {
                        const std::string joint = hit.name ? hit.name : "";
                        const bool head = joint.find("Head") != std::string::npos ||
                                          joint.find("Neck") != std::string::npos ||
                                          joint.find("Hair") != std::string::npos ||
                                          joint.find("Face") != std::string::npos;
                        fx.spawnBurst(0.0f, head ? 1.47f : 1.18f, -0.06f,
                                      head ? FxSystem::Heart : FxSystem::Circle,
                                      head ? 9 : 5);
                        SDL_Log("pick: joint=%s dist=%.3f kind=%s", joint.c_str(),
                                hit.distance, head ? "head" : "body");
                        if (head && waveOn) {
                            waveUntil = static_cast<float>(SDL_GetTicks() - start) /
                                            1000.0f + 1.5f;
                            SDL_Log("Wave: triggered by head pat");
                        }
                    }
                }
            } else if (ev.type == SDL_EVENT_MOUSE_BUTTON_UP && ev.button.button == SDL_BUTTON_LEFT) {
                dragging = false;
                SDL_CaptureMouse(false);
                if (dynamicsOn) {
                    const DynamicsBodyState body = dynamics.state();
                    SDL_Log("Dynamics release: x=%.4f y=%.4f vx=%.4f vy=%.4f squash=%.4f",
                            body.x, body.y, body.vx, body.vy, body.squash);
                }
            } else if (ev.type == SDL_EVENT_MOUSE_MOTION && dragging) {
                if (SDL_GetModState() & SDL_KMOD_ALT) {
                    orbitCamera.yaw += ev.motion.xrel * 0.006f;
                    orbitCamera.pitch += ev.motion.yrel * 0.006f;
                    orbitCamera.pitch = std::clamp(orbitCamera.pitch, orbitCamera.minPitch,
                                                   orbitCamera.maxPitch);
                    orbitTouched = true;
                } else {
                    float mx = 0.0f, my = 0.0f;
                    SDL_GetGlobalMouseState(&mx, &my);
                    SDL_SetWindowPosition(win, winStartX + static_cast<int>(mx - dragStartX),
                                               winStartY + static_cast<int>(my - dragStartY));
                }
            } else if (ev.type == SDL_EVENT_MOUSE_WHEEL &&
                       (SDL_GetModState() & SDL_KMOD_ALT)) {
                orbitCamera.distance -= ev.wheel.y * 0.4f;
                orbitCamera.distance = std::clamp(orbitCamera.distance,
                                                  orbitCamera.minDistance,
                                                  orbitCamera.maxDistance);
                orbitTouched = true;
            }
        }

        if (orbitTouched) orbitCamera.applyTo(scene.camera());
        if (emotionBus.pollAll(emotionFrames)) {
            if (emotionFrames.size() > 1) {
                SDL_Log("Emotion batch: %d frames", static_cast<int>(emotionFrames.size()));
            }
            bool formMissingLogged = false;
            for (const auto& emotion : emotionFrames) {
                if (emotion.hasViseme) {
                    liveViseme = emotion.viseme;
                    liveVisemeWeight = emotion.visemeWeight;
                }
                PerformanceParams perf;
                perf.breathRate = emotion.performance.breathRate;
                perf.breathDepth = emotion.performance.breathDepth;
                perf.swayAmp = emotion.performance.swayAmp;
                perf.headTilt = emotion.performance.headTilt;
                perf.springStiffness = emotion.performance.springStiffness;
                perf.springDrag = emotion.performance.springDrag;
                // Remember the packet's pose so the per-frame cursor-gaze pass
                // can keep handing it to the model without erasing lean.
                emoGazeX = emotion.gazeX;
                emoGazeY = emotion.gazeY;
                emoGazeWeight = emotion.gazeWeight;
                emoLeanX = emotion.leanX;
                emoLeanY = emotion.leanY;
                emoLeanWeight = emotion.leanWeight;
                auto applyTo = [&](Model& target) {
                    if (!target.applyEmotion(emotion.emotion, emotion.intensity,
                                             emotion.attackMs, emotion.releaseMs)) {
                        return false;
                    }
                    target.setSpeaking(emotion.speaking, emotion.level);
                    target.applyGazeLean(emotion.gazeX, emotion.gazeY, emotion.gazeWeight,
                                         emotion.leanX, emotion.leanY, emotion.leanWeight);
                    target.applyPerformance(perf, emotion.attackMs, emotion.releaseMs);
                    return true;
                };
                const bool applied = applyTo(model);
                if (formModel) applyTo(*formModel);

                if (!emotion.form.empty()) {
                    if (emotion.form == "adult" || emotion.form == "chibi") {
                        if (formNode) {
                            const bool chibi = emotion.form == "chibi";
                            requireNode(scene, "whale").setVisible(!chibi);
                            formNode->setVisible(chibi);
                            SDL_Log("Form: %s", chibi ? "chibi" : "adult");
                        } else if (emotion.form == "chibi" && !formMissingLogged) {
                            SDL_Log("Form ignored: chibi (no --form2)");
                            formMissingLogged = true;
                        }
                    } else {
                        SDL_Log("Form ignored: %s (expected adult|chibi)",
                                emotion.form.c_str());
                    }
                }

                if (applied) {
                    Model& active = (formNode && formNode->visible())
                                        ? *formModel : model;
                    SDL_Log("Emotion: %s intensity=%.2f attack=%.0fms release=%.0fms "
                            "gaze=(%.2f,%.2f)@%.2f lean=(%.2f,%.2f)@%.2f source=%s face=%s "
                            "card=%s card_ttl=%.0fms speaking=%d level=%.2f mouth=%.2f "
                            "perf=%.2fx/%.2f/%.2f/%.2f/%.2fx/%.2fx",
                            emotion.emotion.c_str(), emotion.intensity,
                            emotion.attackMs, emotion.releaseMs,
                            emotion.gazeX, emotion.gazeY, emotion.gazeWeight,
                            emotion.leanX, emotion.leanY, emotion.leanWeight,
                            emotion.source.empty() ? "unknown" : emotion.source.c_str(),
                            active.faceName(), emotion.card.empty() ? "-" : emotion.card.c_str(),
                            emotion.cardTtlMs, emotion.speaking ? 1 : 0, emotion.level,
                            active.mouthOpen(),
                            emotion.performance.breathRate,
                            emotion.performance.breathDepth,
                            emotion.performance.swayAmp,
                            emotion.performance.headTilt,
                            emotion.performance.springStiffness,
                            emotion.performance.springDrag);
                } else {
                    SDL_Log("Emotion ignored: %s (raw %.80s)", emotion.emotion.c_str(),
                            emotion.raw.c_str());
                }
                handleEmotionCard(emotion);
            }
        }

        int pw = 0, ph = 0;
        SDL_GetWindowSizeInPixels(win, &pw, &ph);
        if (pw <= 0 || ph <= 0) {
            SDL_Delay(16);
            continue;
        }

        int winX = 0, winY = 0;
        SDL_GetWindowPosition(win, &winX, &winY);
        const float motionX = static_cast<float>(winX - lastWinX);
        const float motionY = static_cast<float>(winY - lastWinY);
        model.setMotionInput(motionX, motionY);
        if (formModel) formModel->setMotionInput(motionX, motionY);
        lastWinX = winX;
        lastWinY = winY;

        float t = static_cast<float>(runtime.elapsed());
        float dt = std::clamp(t - lastT, 0.0f, 0.1f);
        lastT = t;

        // Pointer tracking runs every frame, not only on mouse-motion events:
        // the window moves under the cursor while dragging and the pet has to
        // re-aim even when the mouse itself is still.
        if (emoGazeWeight <= 0.05f) {
            // Window position and global mouse are both in desktop units, while
            // pw/ph are drawable pixels. Normalize against the logical size so a
            // 150% DPI monitor does not double the gaze angle.
            int ww = pw, wh2 = ph;
            SDL_GetWindowSize(win, &ww, &wh2);
            if (ww <= 0 || wh2 <= 0) { ww = pw; wh2 = ph; }
            float anchorX = static_cast<float>(winX) + ww * 0.5f;
            float anchorY = static_cast<float>(winY) + wh2 * 0.30f;
            // Prefer the head bone projected through last frame's view-projection
            // over the old fixed 30%-height guess. On the first frame (nothing
            // drawn yet) or if the name does not resolve, keep the fallback.
            Model* headModel = (formNode && formNode->visible() && formModel)
                                   ? formModel.get() : &model;
            float hx = 0.0f, hy = 0.0f;
            if (headModel && headModel->projectJoint("Head", hx, hy)) {
                anchorX = static_cast<float>(winX) + (hx * 0.5f + 0.5f) * ww;
                anchorY = static_cast<float>(winY) + (0.5f - hy * 0.5f) * wh2;
            }
            float mx = 0.0f, my = 0.0f;
            SDL_GetGlobalMouseState(&mx, &my);
            const bool inside =
                mx >= static_cast<float>(winX) - 24.0f &&
                mx <= static_cast<float>(winX + ww) + 24.0f &&
                my >= static_cast<float>(winY) - 24.0f &&
                my <= static_cast<float>(winY + wh2) + 24.0f;
            float gx = (mx - anchorX) / (ww * 0.5f);
            float gy = (anchorY - my) / (wh2 * 0.5f);
            if (std::sqrt(gx * gx + gy * gy) < 0.12f) {
                gx = gy = 0.0f;
            }
            gx = std::clamp(gx, -1.0f, 1.0f);
            gy = std::clamp(gy, -0.85f, 0.85f);
            const float targetWeight = (inside && !dragging) ? 0.55f : 0.0f;
            const float aimAlpha = 1.0f - std::exp(-10.0f * dt);
            const float weightAlpha = 1.0f - std::exp(-6.0f * dt);
            cursorGazeX += (gx - cursorGazeX) * aimAlpha;
            cursorGazeY += (gy - cursorGazeY) * aimAlpha;
            cursorGazeWeight += (targetWeight - cursorGazeWeight) * weightAlpha;
            if (cursorGazeOn && gazeLogFrame++ % 60 == 0 &&
                std::getenv("WHALE3D_GAZE_TRACE")) {
                SDL_Log("gaze: mouse=(%.0f,%.0f) anchor=(%.0f,%.0f) rel=(%.2f,%.2f) at=%.2f",
                        mx, my, anchorX, anchorY, cursorGazeX, cursorGazeY,
                        cursorGazeWeight);
            }
        } else {
            cursorGazeWeight += (0.0f - cursorGazeWeight) * (1.0f - std::exp(-6.0f * dt));
        }
        // 0.74/0.75 integration: true look-at for the cursor aim, two-bone IK
        // with a weight envelope for the pat gesture. Both run before
        // renderer->update() so the pose set here is the one uploaded this frame.
        Model* aimModel = (formNode && formNode->visible() && formModel)
                              ? formModel.get() : &model;
        const bool emoGazeOn = emoGazeWeight > 0.05f;
        bool headAimActive = false;
        if (aimModel && lookAtOn && !emoGazeOn && cursorGazeWeight > 0.02f) {
            headAimActive = aimModel->setLookAt(
                "Head", cursorGazeX * 0.85f, 1.34f + cursorGazeY * 0.55f, 1.60f,
                std::min(1.0f, cursorGazeWeight * 1.5f), 26.0f);
            if (!headAimActive && !lookAtWarned) {
                lookAtWarned = true;
                SDL_Log("LookAt: Head joint unavailable; keeping the 2-D gaze layer");
            }
        } else if (aimModel) {
            aimModel->clearLookAt();
        }
        // The layer must not add its own yaw while look-at owns the aim.
        const float gazeLayerWeight =
            emoGazeOn ? emoGazeWeight : (headAimActive ? 0.0f : cursorGazeWeight);
        if (std::getenv("WHALE3D_LOOKAT_TRACE")) {
            static int lookFrame = 0;
            if (lookFrame++ % 30 == 0) {
                float ax = 0.0f, ay = 0.0f, az = 0.0f;
                const bool axis = aimModel &&
                    aimModel->jointAxis("Head", 0.0f, 0.0f, 1.0f, ax, ay, az);
                SDL_Log("look: active=%d weight=%.2f gaze=(%.2f,%.2f) "
                        "layer=%.2f axis=%d (%.2f,%.2f,%.2f)", headAimActive,
                        cursorGazeWeight, cursorGazeX, cursorGazeY, gazeLayerWeight,
                        axis, ax, ay, az);
            }
        }
        model.applyGazeLean(emoGazeOn ? emoGazeX : cursorGazeX,
                            emoGazeOn ? emoGazeY : cursorGazeY,
                            gazeLayerWeight,
                            emoLeanX, emoLeanY, emoLeanWeight);
        if (formModel) {
            formModel->applyGazeLean(emoGazeOn ? emoGazeX : cursorGazeX,
                                     emoGazeOn ? emoGazeY : cursorGazeY,
                                     gazeLayerWeight,
                                     emoLeanX, emoLeanY, emoLeanWeight);
        }
        // Head pat raises the right hand. Install happens at pat time: a chain
        // installed at weight 0 is removed by the engine contract, so the first
        // frame uses a minimal weight and the envelope does the rest.
        if (aimModel && waveOn) {
            const bool patting = t < waveUntil;
            if (patting) {
                if (!waveChainOk || waveInstalledOn != aimModel) {
                    // The two rigs name the same arm differently: the adult body
                    // is VRM-style (RightArm), the Q body is Blender-style
                    // (UpperArm.R) and mirrors the X axis. The target is placed
                    // beside that body's own head, so neither rig needs a magic
                    // constant tuned to its proportions.
                    struct BodyRig {
                        const char* root;
                        const char* mid;
                        const char* end;
                    };
                    static const BodyRig kRigs[] = {
                        {"RightArm", "RightForeArm", "RightHand"},
                        {"UpperArm.R", "ForeArm.R", "Hand.R"},
                    };
                    float hx = 0.0f, hy = 0.0f, hz = 0.0f;
                    const bool headOk = aimModel->jointPosition("Head", hx, hy, hz);
                    waveChainOk = false;
                    for (const BodyRig& rig : kRigs) {
                        float rx = 0.0f, ry = 0.0f, rz = 0.0f;
                        if (!aimModel->jointPosition(rig.root, rx, ry, rz)) continue;
                        const float side = rx >= 0.0f ? 1.0f : -1.0f;
                        // The Q body's arm is shorter, so a head-relative
                        // offset that reads as "beside the head" on the adult
                        // folds the forearm across the chest here. Measured
                        // once from the shoulder bone instead: the reach that
                        // keeps the elbow outside the torso.
                        float sx = 0.0f, sy = 0.0f, sz = 0.0f;
                        const bool shoulderOk =
                            aimModel->jointPosition(rig.root, rx, ry, rz) &&
                            aimModel->jointPosition(rig.mid, sx, sy, sz);
                        const float reach = shoulderOk
                            ? std::sqrt((sx - rx) * (sx - rx) + (sy - ry) * (sy - ry) +
                                        (sz - rz) * (sz - rz)) * 2.0f
                            : 0.42f;
                        const float outX = std::clamp(reach * 0.62f, 0.20f, 0.44f);
                        const float tx = headOk ? hx + side * outX : side * 0.42f;
                        const float ty = headOk ? hy + 0.14f : 1.70f;
                        const float tz = headOk ? hz + 0.08f : 0.10f;
                        if (aimModel->setTwoBoneIK("wave", rig.root, rig.mid,
                                                   rig.end, tx, ty, tz, 0.001f)) {
                            waveChainOk = true;
                            SDL_Log("Wave: chain %s ready target=(%.3f,%.3f,%.3f)",
                                    rig.root, tx, ty, tz);
                            break;
                        }
                    }
                    waveInstalledOn = aimModel;
                    if (!waveChainOk) {
                        SDL_Log("Wave: no usable right-arm chain on this body");
                    }
                }
                if (waveChainOk) {
                    aimModel->setTwoBoneIKWeight("wave", 1.0f, 0.25f);
                }
            } else if (waveChainOk) {
                // Zero weight is also the removal signal: fade out, then forget
                // the chain so the next pat installs a fresh one.
                aimModel->setTwoBoneIKWeight("wave", 0.0f, 0.50f);
                waveChainOk = false;
                waveInstalledOn = nullptr;
            }
        }
        if (dynamicsOn) {
            // A dragged window leaves the body behind, then the 0.90 leak in
            // DragTarget pulls it back to the centre. The target may overshoot
            // the body bounds so a sustained drag compresses the edge spring.
            dragTarget.push(motionX, motionY);
            dynamics.setTarget(dragTarget.x, dragTarget.y);
            dynamics.update(dt);
            const DynamicsBodyState body = dynamics.state();
            whaleNode.transform().position =
                wg::vec3(whaleBasePosition.x + body.x,
                         whaleBasePosition.y + body.y,
                         whaleBasePosition.z);
            whaleNode.transform().scale =
                wg::vec3(whaleBaseScale.x * body.scaleX,
                         whaleBaseScale.y * body.scaleY,
                         whaleBaseScale.z * body.scaleX);
            if (std::getenv("WHALE3D_DYNAMICS_TRACE")) {
                static int traceFrame = 0;
                if (traceFrame++ % 30 == 0) {
                    SDL_Log("Dynamics frame=%d target=(%.3f,%.3f) x=%.4f y=%.4f "
                            "squash=%.4f", traceFrame, dynamics.targetX(),
                            dynamics.targetY(), body.x, body.y, body.squash);
                }
            }
        }
        if (animationReady) {
            if (model.clipName() != lastModelClip) {
                std::string error;
                if (animation.request(model.clipName(), "external", -1, -1.0f, &error)) {
                    SDL_Log("anim sync external base=%s", model.clipName());
                } else {
                    SDL_Log("anim external base ignored: %s", error.c_str());
                }
            }
            const auto decision = animation.advance(dt * 1000.0f, 4);
            if (decision.changed) {
                SDL_Log("anim state: %s clip=%s priority=%d source=%s",
                        decision.stateId.c_str(), decision.clip.c_str(),
                        decision.priority,
                        decision.source.empty() ? "default" : decision.source.c_str());
            }
            applyBaseClipDecision(decision, model);
            lastModelClip = model.clipName();

            cardQueue.tick(dt * 1000.0f);
            if (cardQueue.dropped() > lastCardDropped) {
                SDL_Log("anim card dropped: total=%d queued=%d",
                        cardQueue.dropped(), cardQueue.size());
                lastCardDropped = cardQueue.dropped();
            }
            if (!cardQueue.empty()) {
                const std::string activeState = animation.activeId();
                const int activePriority = animation.priorityFor(activeState);
                const bool activeIsBase = activeState.empty() ||
                                          isBaseAnimationState(activeState);
                CardQueue::Request queued;
                if (cardQueue.popReady(activePriority, activeIsBase, queued)) {
                    std::string error;
                    if (requestCardState(animation, queued.stateId, "queue",
                                         queued.displayTtlMs, error)) {
                        if (spriteReady &&
                            sprite.showCard(queued.cardId, queued.displayTtlMs)) {
                            SDL_Log("Sprite card queued: %s state=%s ttl=%.0fms "
                                    "active=%s queued_left=%d",
                                    queued.cardId.c_str(), queued.stateId.c_str(),
                                    queued.displayTtlMs, animation.activeId().c_str(),
                                    cardQueue.size());
                        } else {
                            SDL_Log("Sprite queued card rejected: %s", queued.cardId.c_str());
                        }
                    } else {
                        SDL_Log("anim queued card failed: %s (%s)",
                                queued.stateId.c_str(), error.c_str());
                    }
                }
            }
        }
        Uint64 updateStart = SDL_GetPerformanceCounter();
        scene.updateWorld();
        {
            PerfStats::Timer timer(perf, perf.current().updateUs);
            for (SceneNode* node : scene.drawList()) {
                node->renderer()->update(t);
            }
            // Probe only after a pose has been evaluated: jointPosition and
            // projectJoint both read the evaluated skeleton.
            if (ikProbeOn && (ikProbeFrame++ % 90) == 0) {
                Model* activeProbe = (formNode && formNode->visible() && formModel)
                                         ? formModel.get() : &model;
                probeBody(activeProbe, activeProbe == &model ? "adult" : "form2");
            }
            sprite.update(dt);
        }
        perf.setContext(model.clipName(), model.faceName(),
                        animationReady ? animation.activeId().c_str() : "");
        updateTicks += SDL_GetPerformanceCounter() - updateStart;
        ++updateFrames;

        // Applied after update(): the face pipeline writes morph weights during
        // update(), so an external shape must land here to survive the frame.
        for (const char* k : visemeKinds) {
            model.clearMorph(k);
            if (formModel) formModel->clearMorph(k);
        }
        if (!liveViseme.empty()) {
            model.setMorph(liveViseme.c_str(), liveVisemeWeight);
            if (formModel) formModel->setMorph(liveViseme.c_str(), liveVisemeWeight);
        }

        fx.update(dt);
        // Opt-in probe: the projected right hand and spring-0 state are the two
        // numbers that tell whether the IK chain and the migrated spring state
        // actually reached the pose.
        if (std::getenv("WHALE3D_WAVE_TRACE")) {
            static int traceFrame = 0;
            if (traceFrame++ % 30 == 0) {
                float hx = 0.0f, hy = 0.0f;
                const bool hand = model.projectJoint("RightHand", hx, hy);
                float px = 0.0f, py = 0.0f, pz = 0.0f;
                float ex = 0.0f, ey = 0.0f, ez = 0.0f;
                const bool handPos = model.jointPosition("RightHand", px, py, pz);
                const bool elbowPos = model.jointPosition("RightForeArm", ex, ey, ez);
                float aX = 0.0f, aZ = 0.0f, vX = 0.0f, vZ = 0.0f;
                const bool spring = model.springState(0, aX, aZ, vX, vZ);
                SDL_Log("trace: wave_left=%.2f hand=%d (%.3f,%.3f) pos=%d "
                        "(%.3f,%.3f,%.3f) elbow=(%.3f,%.3f,%.3f) spring0=%d "
                        "(%.3f,%.3f)", waveUntil - t, hand, hx, hy, handPos,
                        px, py, pz, ex, ey, ez, spring, aX, aZ);
            }
        }
        const Mat4 viewProj = scene.camera().viewProjection(
            static_cast<float>(pw) / static_cast<float>(ph));

        mainDev.viewport(0, 0, pw, ph);
        mainDev.clear(0.0f, 0.0f, 0.0f, 0.0f);
        {
            passRenderer.beginPass(RenderPass::Model);
            PerfStats::Timer timer(perf, perf.current().renderUs);
            for (SceneNode* node : scene.drawList()) {
                node->renderer()->draw(viewProj.m, node->worldMatrix().m);
            }
            passRenderer.endPass();
        }

        if (hitW != pw || hitH != ph) {
            hitW = pw;
            hitH = ph;
            hitMask.assign(static_cast<size_t>(hitW) * hitH * 4, 0);
            // A resize invalidates the PBO size; initReadback reallocates.
            mainDev.destroyReadback();
        }
        mainDev.readBuffer(GL_BACK);
        {
            passRenderer.beginPass(RenderPass::HitMask);
            PerfStats::Timer timer(perf, perf.current().readbackUs);
            if (asyncHitMask) {
                // Fetch the frame the GPU finished since last tick, then start
                // this frame's read. Neither call waits for the current frame.
                mainDev.fetchReadback(hitMask.data(), hitMask.size());
                mainDev.requestReadback(0, 0, pw, ph);
            } else {
                mainDev.readPixels(0, 0, pw, ph, GL_RGBA, GL_UNSIGNED_BYTE,
                                   hitMask.data());
            }
            passRenderer.endPass();
        }

        fx.draw(mainDev, viewProj, scene.camera().eye,
                scene.camera().center, scene.camera().up);
        static bool hitMaskLogged = false;
        static int hitMaskFrames = 0;
        if (!hitMaskLogged && hitW > 0 && hitH > 0) {
            const int cx = hitW / 2;
            const int cy = hitH / 2;
            const unsigned char a = hitMask[(static_cast<size_t>(hitH - 1 - cy) * hitW + cx) * 4 + 3];
            // The async path has nothing to show on the very first frame: its
            // first map happens one frame late, so waiting for real content
            // keeps this line from reporting a misleading zero.
            if (a > 0 || ++hitMaskFrames > 4) {
                SDL_Log("Hit mask ready: %dx%d center_alpha=%u", hitW, hitH, a);
                hitMaskLogged = true;
            }
        }

        // The overlay owns the card when available.  Keep the fallback path
        // for machines where a second transparent GL window cannot be created.
        if (!spriteOverlay) {
            passRenderer.beginPass(RenderPass::Sprite);
            sprite.draw(pw, ph);
            passRenderer.endPass();
        }
        const SpriteLayer::PixelRect cardRect =
            sprite.visible() ? sprite.lastRect() : SpriteLayer::PixelRect{};
        if (std::getenv("WHALE3D_SPRITE_TRACE") && cardRect.width > 0 && cardRect.height > 0) {
            static int traceFrame = 0;
            if (traceFrame++ % 30 == 0) {
                SDL_Log("Sprite rect: (%d,%d %dx%d)",
                        cardRect.x, cardRect.y, cardRect.width, cardRect.height);
            }
        }
        passRenderer.beginPass(RenderPass::Region);
        static int regionFrame = 0;
        if (regionFrame++ % 6 == 0) {
            PerfStats::Timer timer(perf, perf.current().regionUs);
            if (spriteOverlay) {
                // Card pixels are intentionally excluded from the main
                // window region; the overlay window draws them and is
                // click-through.
                shell.setMainRegion(win, hitMask.data(), hitW, hitH);
            } else {
                shell.setMainRegion(win, hitMask.data(), hitW, hitH,
                                       cardRect.x, cardRect.y,
                                       cardRect.x + cardRect.width,
                                       cardRect.y + cardRect.height);
            }
        }
        if (spriteOverlay && cardRect.width > 0 &&
            (cardRect.x != overlayCardX || cardRect.y != overlayCardY ||
             cardRect.width != overlayCardW || cardRect.height != overlayCardH)) {
            PerfStats::Timer timer(perf, perf.current().regionUs);
            shell.setOverlayRegion(cardRect.x, cardRect.y, cardRect.width,
                                      cardRect.height);
            overlayCardX = cardRect.x;
            overlayCardY = cardRect.y;
            overlayCardW = cardRect.width;
            overlayCardH = cardRect.height;
        }
        passRenderer.endPass();

        {
            PerfStats::Timer timer(perf, perf.current().swapUs);
            SDL_GL_SwapWindow(win);
        }

        if (spriteOverlay && overlayWin && overlayCtx) {
            const bool mainHidden =
                (SDL_GetWindowFlags(win) & SDL_WINDOW_HIDDEN) != 0;
            const bool wantOverlay = !mainHidden && sprite.visible();
            if (wantOverlay) {
                if (!overlayShown) {
                    SDL_SetWindowPosition(overlayWin, winX, winY);
                    SDL_SetWindowAlwaysOnTop(overlayWin, true);
                    SDL_ShowWindow(overlayWin);
                    shell.attachClickThrough(overlayWin);
                    overlayShown = true;
                    overlayX = winX;
                    overlayY = winY;
                } else if (overlayX != winX || overlayY != winY) {
                    SDL_SetWindowPosition(overlayWin, winX, winY);
                    overlayX = winX;
                    overlayY = winY;
                }
                SDL_GL_MakeCurrent(overlayWin, overlayCtx);
                int ow = 0, oh = 0;
                SDL_GetWindowSizeInPixels(overlayWin, &ow, &oh);
                overlayDev.viewport(0, 0, ow, oh);
                overlayDev.disable(GL_DEPTH_TEST);
                overlayDev.clear(0.0f, 0.0f, 0.0f, 0.0f);
                {
                    passRenderer.beginPass(RenderPass::Sprite);
                    PerfStats::Timer timer(perf, perf.current().overlayUs);
                    sprite.draw(ow, oh);
                    SDL_GL_SwapWindow(overlayWin);
                    passRenderer.endPass();
                }
                SDL_GL_MakeCurrent(win, ctx);
                mainDev.enable(GL_DEPTH_TEST);
            } else if (overlayShown) {
                SDL_HideWindow(overlayWin);
                overlayShown = false;
            }
        }

        ++frames;
        passRenderer.endFrame();
        perf.endFrame();
        perf.maybeLog();
        Uint64 now = SDL_GetTicks();
        if (now - lastLog >= 1000) {
            float fps = static_cast<float>(frames) * 1000.0f / static_cast<float>(now - lastLog);
            double updateUs = updateFrames > 0
                ? (double)updateTicks * 1e6 / (double)perfFreq / (double)updateFrames
                : 0.0;
            displayFps = fps;
            SDL_Log("fps=%.1f triangles=%d update_us=%.2f animator=%s clip=%s face=%s %s",
                    fps, model.triangleCount(), updateUs, model.animatorName(),
                    model.clipName(), model.faceName(), passRenderer.describe().c_str());
            frames = 0;
            updateFrames = 0;
            updateTicks = 0;
            lastLog = now;
        }
        if (inspectReady && now - lastInspect >= 500) {
            double rssMb = 0.0, privateMb = 0.0;
            PerfStats::memoryMb(rssMb, privateMb);
            char info[640];
            std::snprintf(info, sizeof(info),
                          "whale3d inspect  fps=%.1f\n"
                          "state=%s clip=%s face=%s\n"
                          "card=%s emotion=%s@%.2f\n"
                          "passes %s\n"
                          "rss=%.1fMB private=%.1fMB\n"
                          "asset=%s",
                          displayFps,
                          animationReady ? animation.activeId().c_str() : "-",
                          model.clipName(), model.faceName(),
                          sprite.card().empty() ? "-" : sprite.card().c_str(),
                          model.emotionName(), model.emotionIntensity(),
                          passRenderer.describeCompact().c_str(),
                          rssMb, privateMb, model.sourcePath().c_str());
            inspectOverlay.update(info);
            lastInspect = now;
        }

        Uint64 target = 33;
        Uint64 elapsed = SDL_GetTicks() - frameStart;
        if (elapsed < target) SDL_Delay(static_cast<Uint32>(target - elapsed));
    }

    SDL_Log("fixed-step: ticks=%llu elapsed=%.4f step=%.6f",
            static_cast<unsigned long long>(runtime.ticks()), runtime.elapsed(),
            runtime.stepSeconds());

    if (spriteOverlay && overlayWin && overlayCtx) {
        SDL_GL_MakeCurrent(overlayWin, overlayCtx);
    } else {
        SDL_GL_MakeCurrent(win, ctx);
    }
    inspectOverlay.shutdown();
    sprite.shutdown();
    if (overlayCtx) SDL_GL_DestroyContext(overlayCtx);
    if (overlayWin) SDL_DestroyWindow(overlayWin);
    ui.shutdown();
    emotionBus.stop();
    model.shutdown();
    if (model2) model2->shutdown();
    if (formModel) formModel->shutdown();
    SDL_GL_DestroyContext(ctx);
    SDL_DestroyWindow(win);
    SDL_Quit();
    return 0;
}


