# VERIFY-002：API Key 落盘加密（DPAPI）

## 修复

新增 `app/secret_store.py`：

- Windows 用 **DPAPI**（`CryptProtectData` / `CryptUnprotectData`），不引入第三方依赖。
- 只处理 `ai.api_key` 和 `ai_profiles[*].api_key`；内存中的 `config` 始终是明文，调用点不用改。
- 落盘前统一 `protect_config()`；读取时 `unprotect_config()` 还原。
- 启动时 `migrate_file()` 把旧明文配置原地迁移为密文，并在同目录留 `config.json.bak`（备份也写密文，不留明文旁路）。
- 密文格式：`dpapi:v1:<base64>`；已加密值幂等，不会二次加密。
- DPAPI 不可用时（非 Windows / 调用失败）保留明文并只打印一次警告，不静默丢 Key。
- 解密失败返回空串，让界面提示重新填写，不拿密文去请求。

## 接入

- `app/main.py`：
  - `import secret_store`
  - `_load_config()` 开头 `secret_store.migrate_file(config_file())`，返回前 `unprotect_config(cfg)`
  - `_flush_config()` 写盘时 `json.dump(secret_store.protect_config(self.config), ...)`
- 其他 `prof.get("api_key")` 调用点保持不变。

## 实测

```powershell
& F:\WhaleGirlPet\.venv\Scripts\python.exe F:\WhaleGirlPet\tools\test_secret_store.py
& F:\WhaleGirlPet\.venv\Scripts\python.exe F:\WhaleGirlPet\tools\test_flush_config.py
```

结果：

- `protect("sk-test-123456")` → 前缀 `dpapi:v1:`，`is_protected=True`
- `unprotect()` 往返等于原值
- 二次 `protect()` 幂等
- `protect_config` / `unprotect_config` 对 `ai` 与 `ai_profiles` 都生效
- 临时 `config.json` 迁移：生成 `.bak`，文件内为 `dpapi:v1:`，第二次迁移返回 `False`（不重复写）
- `.bak` 内也是 `dpapi:v1:`，`has_plaintext_key=False`
- `_flush_config()` 用临时路径验证：落盘为密文，`unprotect_config` 回读等于原值

## 边界

- DPAPI 绑定当前 Windows 用户；把 `config.json` 拷到另一台机器/另一个用户，密文解不开，需要重新填 Key。这是预期行为。
- 当前测试机 `config.json` 没有非空 API Key（`has_plaintext_key=False`），所以本次没有实际改写用户配置；逻辑已用临时文件验证。
- `config.json.bak` 里也是密文，不是明文；迁移后仍建议确认 Key 正常再删除备份。
