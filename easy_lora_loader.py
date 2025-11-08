import os
from typing import List, Optional, Tuple

import folder_paths
from nodes import LoraLoader


class EasyLoraLoader(LoraLoader):
    """
    A forgiving LoRA loader that accepts a free-form hint string and resolves
    it to the first matching LoRA found in the ComfyUI loras list.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": ("MODEL",),
                "lora_hint": ("STRING", {"default": ""}),
                "strength_model": (
                    "FLOAT",
                    {"default": 1.0, "min": -100.0, "max": 100.0, "step": 0.01},
                ),
            }
        }

    RETURN_TYPES = ("MODEL", "STRING")
    RETURN_NAMES = ("MODEL", "lora_full_path")
    FUNCTION = "load_easylora_model_only"
    CATEGORY = "EasyFilePaths"
    DESCRIPTION = "Resolve a LoRA by name fragment and load it (model only)."

    def _generate_hint_candidates(self, hint: str) -> List[str]:
        """
        Generate possible candidates for the provided hint.
        - Normalize path separators
        - If no extension, try .safetensors and .pt
        - Always include the raw normalized hint as a fallback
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
            candidates.append(f"{base}.safetensors")
            candidates.append(f"{base}.pt")
        return candidates

    def _resolve_lora(self, hint: str) -> str:
        """
        Resolve the hint to a lora list item string as returned by
        folder_paths.get_filename_list('loras').
        Matching precedence (case-insensitive):
          1) exact match against list item
          2) endswith match
          3) contains match
        Returns the first match found. Raises ValueError if none found.
        """
        candidates = self._generate_hint_candidates(hint)
        if not candidates:
            raise ValueError("EasyLoraLoader: Empty 'lora_hint' provided.")

        items = folder_paths.get_filename_list("loras") or []
        if not items:
            raise ValueError("EasyLoraLoader: No LoRAs found in the 'loras' directory list.")

        # Prepare normalized index
        normalized_items: List[Tuple[str, str]] = []
        for item in items:
            normalized_items.append((item, item.replace("\\", "/").lower()))

        # Normalize candidates to lower for comparison (also as forward slash)
        norm_candidates = [c.replace("\\", "/").lower() for c in candidates]

        # 1) exact match
        for cand in norm_candidates:
            for original, lower_item in normalized_items:
                if lower_item == cand:
                    return original

        # 2) endswith match
        ends_matches: List[str] = []
        for cand in norm_candidates:
            for original, lower_item in normalized_items:
                if lower_item.endswith(cand):
                    ends_matches.append(original)
        if ends_matches:
            if len(ends_matches) > 1:
                print(
                    f"EasyLoraLoader: Multiple LoRAs matched by endswith for '{hint}'. "
                    f"Using first of {len(ends_matches)} matches: {ends_matches[0]}"
                )
            return ends_matches[0]

        # 3) contains match
        contains_matches: List[str] = []
        for cand in norm_candidates:
            for original, lower_item in normalized_items:
                if cand in lower_item:
                    contains_matches.append(original)
        if contains_matches:
            if len(contains_matches) > 1:
                print(
                    f"EasyLoraLoader: Multiple LoRAs matched by contains for '{hint}'. "
                    f"Using first of {len(contains_matches)} matches: {contains_matches[0]}"
                )
            return contains_matches[0]

        raise ValueError(
            f"EasyLoraLoader: Could not resolve LoRA from hint '{hint}'. "
            f"Checked {len(items)} available LoRAs."
        )

    def load_easylora_model_only(self, model, lora_hint, strength_model):
        resolved_name = self._resolve_lora(lora_hint)
        full_path = folder_paths.get_full_path("loras", resolved_name)
        loaded_model = self.load_lora(model, None, resolved_name, strength_model, 0)[0]
        return (loaded_model, full_path)


NODE_CLASS_MAPPINGS = {
    "EasyLoraLoader": EasyLoraLoader
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "EasyLoraLoader": "Easy Lora Loader"
}


