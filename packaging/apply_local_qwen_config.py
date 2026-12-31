import json
from pathlib import Path


ENV_PATH = Path(r"D:\1.Projcct\AI智能体\04-production\sidecar\.env")
CONFIG_PATH = Path(r"D:\Codex\WeChat-AI-Vue\wechat_config_dev.json")


def main() -> None:
    values = {}
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()

    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    api = config.setdefault("openai_api", {})
    api["api_base"] = values.get("WORKSHOP_LLM_BASE_URL", api.get("api_base", ""))
    api["api_key"] = values.get("WORKSHOP_LLM_API_KEY", api.get("api_key", ""))
    api["model"] = "deepseek-v4.1-flash-1214"
    config["ai_engine"] = "openai_api"
    CONFIG_PATH.write_text(json.dumps(config, ensure_ascii=False, indent=4) + "\n", encoding="utf-8")
    print(api["api_base"])
    print(api["model"])
    print("key_present", bool(api["api_key"]))


if __name__ == "__main__":
    main()
