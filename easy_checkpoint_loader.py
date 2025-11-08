import os
from typing import List, Tuple

import folder_paths
import comfy


class EasyCheckpointLoader:
    """
    A forgiving checkpoint loader that accepts free-form hints for both
    the config and checkpoint and resolves them to the first matches.
    Returns MODEL, CLIP, VAE along with checkpoint absolute file path.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "ckpt_hint": ("STRING", {"default": ""}),
            }
        }

    RETURN_TYPES = ("MODEL", "CLIP", "VAE", "STRING")
    RETURN_NAMES = ("MODEL", "CLIP", "VAE", "ckpt_full_path")
    FUNCTION = "load_easy_checkpoint"
    CATEGORY = "EasyFilePaths"
    DESCRIPTION = "Resolve config and checkpoint by name fragments and load the checkpoint."

    def _generate_candidates(self, hint: str, exts: List[str]) -> List[str]:
        """
        Generate possible candidates for the provided hint.
        - Normalize path separators
        - If no extension, try provided extensions in order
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
            for e in exts:
                candidates.append(f"{base}{e}")
        return candidates

    def _resolve_from_list(self, hint: str, list_key: str, default_exts: List[str]) -> str:
        """
        Resolve a hint against folder_paths.get_filename_list(list_key)
        using precedence (case-insensitive): exact -> endswith -> contains.
        Returns the original list item string on success; raises ValueError otherwise.
        """
        candidates = self._generate_candidates(hint, default_exts)
        if not candidates:
            raise ValueError(f"EasyCheckpointLoader: Empty hint provided for '{list_key}'.")

        items = folder_paths.get_filename_list(list_key) or []
        if not items:
            raise ValueError(f"EasyCheckpointLoader: No files found for list '{list_key}'.")

        normalized_items: List[Tuple[str, str]] = []
        for item in items:
            normalized_items.append((item, item.replace("\\", "/").lower()))

        norm_candidates = [c.replace("\\", "/").lower() for c in candidates]

        # 1) exact
        for cand in norm_candidates:
            for original, lower_item in normalized_items:
                if lower_item == cand:
                    return original

        # 2) endswith
        ends_matches: List[str] = []
        for cand in norm_candidates:
            for original, lower_item in normalized_items:
                if lower_item.endswith(cand):
                    ends_matches.append(original)
        if ends_matches:
            if len(ends_matches) > 1:
                print(
                    f"EasyCheckpointLoader: Multiple files matched by endswith for '{hint}' in '{list_key}'. "
                    f"Using first of {len(ends_matches)} matches: {ends_matches[0]}"
                )
            return ends_matches[0]

        # 3) contains
        contains_matches: List[str] = []
        for cand in norm_candidates:
            for original, lower_item in normalized_items:
                if cand in lower_item:
                    contains_matches.append(original)
        if contains_matches:
            if len(contains_matches) > 1:
                print(
                    f"EasyCheckpointLoader: Multiple files matched by contains for '{hint}' in '{list_key}'. "
                    f"Using first of {len(contains_matches)} matches: {contains_matches[0]}"
                )
            return contains_matches[0]

        raise ValueError(
            f"EasyCheckpointLoader: Could not resolve hint '{hint}' in list '{list_key}'. "
            f"Checked {len(items)} available files."
        )

    def load_easy_checkpoint(self, ckpt_hint):
        # Resolve checkpoint (try .safetensors/.ckpt/.pt)
        resolved_ckpt = self._resolve_from_list(ckpt_hint, "checkpoints", [".safetensors", ".ckpt", ".pt"])

        ckpt_path = folder_paths.get_full_path("checkpoints", resolved_ckpt)

        # Prefer ComfyUI's config guesser if available
        if hasattr(comfy.sd, "load_checkpoint_guess_config"):
            guess_result = comfy.sd.load_checkpoint_guess_config(
                ckpt_path,
                output_vae=True,
                output_clip=True,
                embedding_directory=folder_paths.get_folder_paths("embeddings"),
            )
            # The guesser may return more than three values depending on model type (e.g. extra heads)
            if isinstance(guess_result, (list, tuple)):
                if len(guess_result) >= 3:
                    model, clip, vae = guess_result[0], guess_result[1], guess_result[2]
                elif len(guess_result) == 2:
                    model, clip = guess_result[0], guess_result[1]
                    vae = None
                elif len(guess_result) == 1:
                    model = guess_result[0]
                    clip = None
                    vae = None
                else:
                    raise ValueError("EasyCheckpointLoader: Unexpected empty result from load_checkpoint_guess_config.")
            elif isinstance(guess_result, dict):
                model = guess_result.get("model")
                clip = guess_result.get("clip")
                vae = guess_result.get("vae")
            else:
                # Fallback to treating as model-only
                model = guess_result
                clip = None
                vae = None
        else:
            # Fallback: try to find any config (best-effort) and warn
            print("EasyCheckpointLoader: Falling back to first available config; guessing not available.")
            configs = folder_paths.get_filename_list("configs") or []
            if not configs:
                raise ValueError("EasyCheckpointLoader: No configs available and guessing is unavailable.")
            fallback_config = configs[0]
            config_path = folder_paths.get_full_path("configs", fallback_config)
            model, clip, vae = comfy.sd.load_checkpoint(
                config_path,
                ckpt_path,
                output_vae=True,
                output_clip=True,
                embedding_directory=folder_paths.get_folder_paths("embeddings"),
            )
        return (model, clip, vae, ckpt_path)


NODE_CLASS_MAPPINGS = {
    "EasyCheckpointLoader": EasyCheckpointLoader
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "EasyCheckpointLoader": "Easy Checkpoint Loader"
}


