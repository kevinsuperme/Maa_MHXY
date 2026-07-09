from __future__ import annotations

try:
    from custom.common.network import env_config, safe_post_json
except ImportError:
    from agent.custom.common.network import env_config, safe_post_json


class SendJinSan:
    """
    Optional Kingsoft Docs reporter.

    Configuration is read from environment variables so repository code never
    carries live AirScript tokens:
    - KDOCS_FILE_ID
    - KDOCS_SCRIPT_ID
    - KDOCS_AIRSCRIPT_TOKEN
    - KDOCS_TARGET_SHEET (default: 工作表1)
    """

    @classmethod
    def send(cls, data_to_send: list, timeout: float = 5.0) -> bool:
        values, missing = env_config({
            "file_id": "KDOCS_FILE_ID",
            "script_id": "KDOCS_SCRIPT_ID",
            "token": "KDOCS_AIRSCRIPT_TOKEN",
        })
        sheet_name = __import__("os").environ.get("KDOCS_TARGET_SHEET", "工作表1")
        if missing:
            print(f"金山文档配置未设置，跳过登记: {', '.join(missing)}")
            return False

        url = f"https://www.kdocs.cn/api/v3/ide/file/{values['file_id']}/script/{values['script_id']}/sync_task"
        headers = {
            "Content-Type": "application/json",
            "AirScript-Token": values["token"],
        }
        payload = {
            "Context": {
                "argv": {
                    "sheetName": sheet_name,
                    "rowData": data_to_send,
                }
            }
        }
        result = safe_post_json(url, headers=headers, payload=payload, timeout=timeout)
        if result.ok:
            print("金山文档登记成功")
            return True
        print(f"金山文档登记失败: {result.error}")
        return False
