from __future__ import annotations

import json
import shutil
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import folder_paths  # type: ignore
except Exception:  # pragma: no cover - local testing fallback
    folder_paths = None


FULL_PACK_CONFIG = {
    "walk_front": [
        "walk_front_00001_",
        "walk_front_00002_",
        "walk_front_00003_",
        "walk_front_00004_",
    ],
    "walk_back": [
        "walk_back_00001_",
        "walk_back_00002_",
        "walk_back_00003_",
        "walk_back_00004_",
    ],
    "walk_left_45": [
        "walk_left_45_00001_",
        "walk_left_45_00002_",
        "walk_left_45_00003_",
        "walk_left_45_00004_",
    ],
    "walk_left_90": [
        "walk_left_90_00001_",
        "walk_left_90_00002_",
        "walk_left_90_00003_",
        "walk_left_90_00004_",
    ],
    "walk_left_135": [
        "walk_left_135_00001_",
        "walk_left_135_00002_",
        "walk_left_135_00003_",
        "walk_left_135_00004_",
    ],
    "walk_right_45": [
        "walk_right_45_00001_",
        "walk_right_45_00002_",
        "walk_right_45_00003_",
        "walk_right_45_00004_",
    ],
    "walk_right_90": [
        "walk_right_90_00001_",
        "walk_right_90_00002_",
        "walk_right_90_00003_",
        "walk_right_90_00004_",
    ],
    "walk_right_135": [
        "walk_right_135_00001_",
        "walk_right_135_00002_",
        "walk_right_135_00003_",
        "walk_right_135_00004_",
    ],
    "breathe": [
        "breathe_00001_",
        "breathe_00002_",
        "breathe_00003_",
        "breathe_00004_",
    ],
    "show": [
        "show_00001_",
        "show_00002_",
        "show_00003_",
        "show_00004_",
        "show_00005_",
        "show_00006_",
        "show_00007_",
        "show_00008_",
        "show_00009_",
        "show_00010_",
        "show_00011_",
        "show_00012_",
    ],
}

FULL_PACK_INTERVALS = {
    "walk_front": {"frameInterval": 200, "loopInterval": 0},
    "walk_back": {"frameInterval": 200, "loopInterval": 0},
    "walk_left_45": {"frameInterval": 200, "loopInterval": 0},
    "walk_left_90": {"frameInterval": 200, "loopInterval": 0},
    "walk_left_135": {"frameInterval": 200, "loopInterval": 0},
    "walk_right_45": {"frameInterval": 200, "loopInterval": 0},
    "walk_right_90": {"frameInterval": 200, "loopInterval": 0},
    "walk_right_135": {"frameInterval": 200, "loopInterval": 0},
    "breathe": {"frameInterval": 280, "loopInterval": 0},
    "show": {"frameInterval": 250, "loopInterval": 0},
}

SINGLE_RIGHT90_CONFIG = {
    "walk_right_90": [
        "walk_right_90_00001_",
        "walk_right_90_00002_",
        "walk_right_90_00003_",
        "walk_right_90_00004_",
    ]
}

SINGLE_RIGHT90_INTERVALS = {
    "walk_right_90": {"frameInterval": 200, "loopInterval": 0}
}

ACTION_INPUT_FIELD_MAP = {
    "walk_front": "walk_front_links",
    "walk_back": "walk_back_links",
    "walk_left_45": "walk_left_45_links",
    "walk_left_90": "walk_left_90_links",
    "walk_left_135": "walk_left_135_links",
    "walk_right_45": "walk_right_45_links",
    "walk_right_90": "walk_right_90_links",
    "walk_right_135": "walk_right_135_links",
    "breathe": "breathe_links",
    "show": "show_links",
}


def _default_output_directory() -> Path:
    if folder_paths is not None:
        try:
            return Path(folder_paths.get_output_directory())  # type: ignore[attr-defined]
        except Exception:
            pass
    return Path.cwd() / "output"


def _parse_links(raw: str) -> list[str]:
    text = (raw or "").strip()
    if not text:
        return []

    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        parsed = None

    if isinstance(parsed, list):
        return [str(item).strip() for item in parsed if str(item).strip()]

    if isinstance(parsed, str):
        text = parsed

    urls: list[str] = []
    for line in text.splitlines():
        for part in line.split(","):
            item = part.strip()
            if item:
                urls.append(item)
    return urls


def _load_resource_links_json(raw: str) -> dict[str, list[str]]:
    text = (raw or "").strip()
    if not text:
        return {}
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("resource_links_json 必须是 JSON object")
    result: dict[str, list[str]] = {}
    for key, value in data.items():
        if isinstance(value, list):
            result[str(key)] = [str(item).strip() for item in value if str(item).strip()]
        elif isinstance(value, str):
            result[str(key)] = _parse_links(value)
        else:
            raise ValueError(f"resource_links_json.{key} 必须是字符串或字符串数组")
    return result


def _validate_pack_name(name: str) -> str:
    cleaned = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in (name or "").strip())
    return cleaned or "action_pack"


def _read_override_json(raw: str, field_name: str) -> dict[str, Any]:
    text = (raw or "").strip()
    if not text:
        return {}
    parsed = json.loads(text)
    if not isinstance(parsed, dict):
        raise ValueError(f"{field_name} 必须是 JSON object")
    return parsed


def _copy_or_download(source: str, destination: Path, timeout_seconds: int) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    parsed = urllib.parse.urlparse(source)

    if parsed.scheme in ("http", "https"):
        with urllib.request.urlopen(source, timeout=timeout_seconds) as response:
            destination.write_bytes(response.read())
        return

    if parsed.scheme == "file":
        source_path = Path(urllib.request.url2pathname(parsed.path))
    else:
        source_path = Path(source)

    if not source_path.exists():
        raise FileNotFoundError(f"资源不存在: {source}")
    shutil.copy2(source_path, destination)


class OCActionPackZipBuilder:
    CATEGORY = "oc/action"
    FUNCTION = "build_pack"
    OUTPUT_NODE = True
    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("zip_path", "pack_dir", "manifest_json")

    @classmethod
    def INPUT_TYPES(cls) -> dict[str, Any]:
        return {
            "required": {
                "pack_mode": (["single_right90", "eight_directions_show_breathe"],),
                "pack_name": ("STRING", {"default": "character_action_pack"}),
                "resource_links_json": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "",
                        "placeholder": '{"walk_right_90":["https://.../1.webp","https://.../2.webp"]}',
                    },
                ),
                "walk_right_90_links": ("STRING", {"multiline": True, "default": ""}),
                "walk_front_links": ("STRING", {"multiline": True, "default": ""}),
                "walk_back_links": ("STRING", {"multiline": True, "default": ""}),
                "walk_left_45_links": ("STRING", {"multiline": True, "default": ""}),
                "walk_left_90_links": ("STRING", {"multiline": True, "default": ""}),
                "walk_left_135_links": ("STRING", {"multiline": True, "default": ""}),
                "walk_right_45_links": ("STRING", {"multiline": True, "default": ""}),
                "walk_right_135_links": ("STRING", {"multiline": True, "default": ""}),
                "breathe_links": ("STRING", {"multiline": True, "default": ""}),
                "show_links": ("STRING", {"multiline": True, "default": ""}),
                "frame_intervals_override_json": ("STRING", {"multiline": True, "default": ""}),
                "output_subdir": ("STRING", {"default": "oc_action_packs"}),
                "download_timeout_seconds": ("INT", {"default": 60, "min": 1, "max": 600}),
                "overwrite": ("BOOLEAN", {"default": True}),
            }
        }

    def build_pack(
        self,
        pack_mode: str,
        pack_name: str,
        resource_links_json: str,
        walk_right_90_links: str,
        walk_front_links: str,
        walk_back_links: str,
        walk_left_45_links: str,
        walk_left_90_links: str,
        walk_left_135_links: str,
        walk_right_45_links: str,
        walk_right_135_links: str,
        breathe_links: str,
        show_links: str,
        frame_intervals_override_json: str,
        output_subdir: str,
        download_timeout_seconds: int,
        overwrite: bool,
    ) -> tuple[str, str, str]:
        if pack_mode == "single_right90":
            config_template = SINGLE_RIGHT90_CONFIG
            frame_intervals = dict(SINGLE_RIGHT90_INTERVALS)
        elif pack_mode == "eight_directions_show_breathe":
            config_template = FULL_PACK_CONFIG
            frame_intervals = dict(FULL_PACK_INTERVALS)
        else:  # pragma: no cover - guarded by INPUT_TYPES
            raise ValueError(f"不支持的 pack_mode: {pack_mode}")

        merged_links = _load_resource_links_json(resource_links_json)
        fallback_inputs = {
            "walk_right_90_links": walk_right_90_links,
            "walk_front_links": walk_front_links,
            "walk_back_links": walk_back_links,
            "walk_left_45_links": walk_left_45_links,
            "walk_left_90_links": walk_left_90_links,
            "walk_left_135_links": walk_left_135_links,
            "walk_right_45_links": walk_right_45_links,
            "walk_right_135_links": walk_right_135_links,
            "breathe_links": breathe_links,
            "show_links": show_links,
        }

        for action_key, field_name in ACTION_INPUT_FIELD_MAP.items():
            if action_key not in merged_links:
                merged_links[action_key] = _parse_links(fallback_inputs[field_name])

        expected_actions = list(config_template.keys())
        prepared_sources: dict[str, list[str]] = {}
        for action_key in expected_actions:
            expected_frame_names = config_template[action_key]
            links = [item for item in merged_links.get(action_key, []) if item]
            if len(links) != len(expected_frame_names):
                raise ValueError(
                    f"{action_key} 需要 {len(expected_frame_names)} 个资源链接，当前收到 {len(links)} 个"
                )
            prepared_sources[action_key] = links

        override_intervals = _read_override_json(frame_intervals_override_json, "frame_intervals_override_json")
        for action_key, override in override_intervals.items():
            if action_key not in frame_intervals:
                continue
            if not isinstance(override, dict):
                raise ValueError(f"frame_intervals_override_json.{action_key} 必须是 object")
            frame_intervals[action_key] = {
                **frame_intervals[action_key],
                **override,
            }

        base_output_dir = _default_output_directory()
        pack_root = base_output_dir / (output_subdir.strip() or "oc_action_packs")
        pack_root.mkdir(parents=True, exist_ok=True)

        safe_pack_name = _validate_pack_name(pack_name)
        pack_dir = pack_root / safe_pack_name
        zip_path = pack_root / f"{safe_pack_name}.zip"

        if overwrite:
            if pack_dir.exists():
                shutil.rmtree(pack_dir)
            if zip_path.exists():
                zip_path.unlink()
        else:
            suffix = datetime.now().strftime("%Y%m%d_%H%M%S")
            pack_dir = pack_root / f"{safe_pack_name}_{suffix}"
            zip_path = pack_root / f"{safe_pack_name}_{suffix}.zip"

        pack_dir.mkdir(parents=True, exist_ok=True)

        download_manifest: dict[str, list[dict[str, str]]] = {}
        for action_key, expected_frame_names in config_template.items():
            download_manifest[action_key] = []
            for source, target_name in zip(prepared_sources[action_key], expected_frame_names):
                destination = pack_dir / f"{target_name}.webp"
                _copy_or_download(source, destination, timeout_seconds=download_timeout_seconds)
                download_manifest[action_key].append(
                    {
                        "source": source,
                        "target": destination.name,
                    }
                )

        (pack_dir / "config.json").write_text(
            json.dumps(config_template, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        (pack_dir / "frame_intervals.json").write_text(
            json.dumps(frame_intervals, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        manifest = {
            "pack_mode": pack_mode,
            "pack_name": pack_dir.name,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "config": config_template,
            "frame_intervals": frame_intervals,
            "sources": download_manifest,
        }
        (pack_dir / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zip_file:
            for file_path in sorted(pack_dir.rglob("*")):
                if file_path.is_file():
                    zip_file.write(file_path, arcname=file_path.relative_to(pack_dir))

        manifest_json = json.dumps(
            {
                "zip_path": str(zip_path),
                "pack_dir": str(pack_dir),
                "pack_mode": pack_mode,
                "files": sorted(path.name for path in pack_dir.iterdir() if path.is_file()),
            },
            ensure_ascii=False,
            indent=2,
        )
        return (str(zip_path), str(pack_dir), manifest_json)


NODE_CLASS_MAPPINGS = {
    "OCActionPackZipBuilder": OCActionPackZipBuilder,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "OCActionPackZipBuilder": "OC Action Pack Zip Builder",
}
