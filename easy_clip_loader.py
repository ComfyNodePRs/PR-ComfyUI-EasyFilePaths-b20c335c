import os
from typing import List, Tuple

import torch
import comfy
import folder_paths


class EasyCLIPLoader:
    """
    A forgiving CLIP/text encoder loader that accepts a free-form hint string,
    resolves it to the first matching text encoder, and loads it.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "clip_hint": ("STRING", {"default": ""}),
                "type": (
                    [
                        "stable_diffusion",
                        "stable_cascade",
                        "sd3",
                        "stable_audio",
                        "mochi",
                        "ltxv",
                        "pixart",
                        "cosmos",
                        "lumina2",
                        "wan",
                        "hidream",
                        "chroma",
                        "ace",
                        "omnigen2",
                        "qwen_image",
                        "hunyuan_image",
                    ],
                    {"default": "stable_diffusion"},
                ),
            },
            "optional": {
                "device": (
                    ["default", "cpu"],
                    {"advanced": True, "default": "default"},
                )
            },
        }

    RETURN_TYPES = ("CLIP", "STRING")
    RETURN_NAMES = ("CLIP", "clip_full_path")
    FUNCTION = "load_easy_clip"
    CATEGORY = "EasyFilePaths"
    DESCRIPTION = "Resolve a CLIP/text encoder by name fragment and load it; outputs full path."

    def _generate_candidates(self, hint: str) -> List[str]:
        """
        Normalize the hint and create candidate filenames.
        Adds common text encoder extensions when missing.
        """
        if not hint:
            return []

        normalized = hint.strip().replace("\\", "/")
        if not normalized:
            return []

        base = normalized
        _, ext = os.path.splitext(base)
        candidates = [base]
        if not ext:
            candidates.extend(
                [
                    f"{base}.safetensors",
                    f"{base}.pt",
                    f"{base}.bin",
                ]
            )
        return candidates

    def _resolve_clip(self, hint: str) -> str:
        """
        Resolve the hint to a text encoder filename using precedence:
        exact -> endswith -> contains (case-insensitive).
        """
        candidates = self._generate_candidates(hint)
        if not candidates:
            raise ValueError("EasyCLIPLoader: Empty 'clip_hint' provided.")

        items = folder_paths.get_filename_list("text_encoders") or []
        if not items:
            raise ValueError("EasyCLIPLoader: No text encoders found in 'text_encoders'.")

        normalized_items: List[Tuple[str, str]] = [
            (item, item.replace("\\", "/").lower()) for item in items
        ]
        norm_candidates = [c.replace("\\", "/").lower() for c in candidates]

        # Exact match
        for cand in norm_candidates:
            for original, lower_item in normalized_items:
                if lower_item == cand:
                    return original

        # Endswith match
        ends_matches: List[str] = []
        for cand in norm_candidates:
            for original, lower_item in normalized_items:
                if lower_item.endswith(cand):
                    ends_matches.append(original)
        if ends_matches:
            if len(ends_matches) > 1:
                print(
                    f"EasyCLIPLoader: Multiple encoders matched by endswith for '{hint}'. "
                    f"Using first of {len(ends_matches)} matches: {ends_matches[0]}"
                )
            return ends_matches[0]

        # Contains match
        contains_matches: List[str] = []
        for cand in norm_candidates:
            for original, lower_item in normalized_items:
                if cand in lower_item:
                    contains_matches.append(original)
        if contains_matches:
            if len(contains_matches) > 1:
                print(
                    f"EasyCLIPLoader: Multiple encoders matched by contains for '{hint}'. "
                    f"Using first of {len(contains_matches)} matches: {contains_matches[0]}"
                )
            return contains_matches[0]

        raise ValueError(
            f"EasyCLIPLoader: Could not resolve text encoder from hint '{hint}'. "
            f"Checked {len(items)} available encoders."
        )

    def load_easy_clip(self, clip_hint, type="stable_diffusion", device="default"):
        resolved_clip = self._resolve_clip(clip_hint)
        clip_path = folder_paths.get_full_path("text_encoders", resolved_clip)

        clip_type = getattr(
            comfy.sd.CLIPType,
            type.upper(),
            comfy.sd.CLIPType.STABLE_DIFFUSION,
        )

        model_options = {}
        if device == "cpu":
            cpu_device = torch.device("cpu")
            model_options["load_device"] = cpu_device
            model_options["offload_device"] = cpu_device

        clip = comfy.sd.load_clip(
            ckpt_paths=[clip_path],
            embedding_directory=folder_paths.get_folder_paths("embeddings"),
            clip_type=clip_type,
            model_options=model_options,
        )
        return (clip, clip_path)


NODE_CLASS_MAPPINGS = {
    "EasyCLIPLoader": EasyCLIPLoader
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "EasyCLIPLoader": "Easy CLIP Loader"
}


