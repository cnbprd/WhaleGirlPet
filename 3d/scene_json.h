#pragma once

// Step 25: scene description. `scene.json` lists objects, each with an asset
// path, a transform and a material override index. This is the data layer for
// acceptance criterion 3 (drive >= 2 objects with their own transform and
// material); rendering the list is the next step.

#include <cstdio>
#include <fstream>
#include <string>
#include <vector>

#include "third_party/json.hpp"

struct SceneObject {
    std::string name;
    std::string model;
    float translation[3] = {0, 0, 0};
    float rotationY = 0.0f;
    float scale = 1.0f;
    int material = -1;
    float color[4] = {1, 1, 1, 1};   // per-object material tint
};

struct SceneDesc {
    std::vector<SceneObject> objects;
    std::string error;
};

inline bool loadSceneJson(const std::string& path, SceneDesc& out) {
    std::ifstream f(path);
    if (!f) {
        out.error = "scene: cannot open " + path;
        return false;
    }
    try {
        nlohmann::json doc;
        f >> doc;
        for (const auto& o : doc.value("objects", nlohmann::json::array())) {
            SceneObject obj;
            obj.name = o.value("name", std::string("object"));
            obj.model = o.value("model", std::string());
            if (o.contains("translation") && o["translation"].size() == 3) {
                for (int i = 0; i < 3; ++i) obj.translation[i] = o["translation"][i].get<float>();
            }
            obj.rotationY = o.value("rotationY", 0.0f);
            obj.scale = o.value("scale", 1.0f);
            obj.material = o.value("material", -1);
            if (o.contains("color") && o["color"].size() >= 3) {
                for (int i = 0; i < 3; ++i) obj.color[i] = o["color"][i].get<float>();
                obj.color[3] = o["color"].size() > 3 ? o["color"][3].get<float>() : 1.0f;
            }
            if (obj.model.empty()) {
                out.error = "scene: object missing model: " + obj.name;
                return false;
            }
            out.objects.push_back(obj);
        }
    } catch (const std::exception& e) {
        out.error = std::string("scene: ") + e.what();
        return false;
    }
    if (out.objects.empty()) {
        out.error = "scene: no objects";
        return false;
    }
    return true;
}
