import os
from typing import List, Tuple

import folder_paths
import comfy
import torch


class EasyUNETLoader:
	"""
	A forgiving UNET loader that accepts a free-form hint string and resolves
	it to the first matching diffusion model found in ComfyUI's diffusion_models list.
	"""

	@classmethod
	def INPUT_TYPES(cls):
		return {
			"required": {
				"unet_hint": ("STRING", {"default": ""}),
				"weight_dtype": (["default", "fp8_e4m3fn", "fp8_e4m3fn_fast", "fp8_e5m2"],),
			}
		}

	RETURN_TYPES = ("MODEL", "STRING")
	RETURN_NAMES = ("MODEL", "unet_full_path")
	FUNCTION = "load_easy_unet"
	CATEGORY = "EasyFilePaths"
	DESCRIPTION = "Resolve a UNET by name fragment and load it, returning model and absolute path."

	def _generate_hint_candidates(self, hint: str) -> List[str]:
		"""
		Generate possible candidates for the provided hint.
		- Normalize path separators
		- If no extension, try .safetensors, .ckpt, .pt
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
			candidates.append(f"{base}.ckpt")
			candidates.append(f"{base}.pt")
		return candidates

	def _resolve_unet(self, hint: str) -> str:
		"""
		Resolve the hint to a diffusion model list item string as returned by
		folder_paths.get_filename_list('diffusion_models').
		Matching precedence (case-insensitive):
		  1) exact match against list item
		  2) endswith match
		  3) contains match
		Returns the first match found. Raises ValueError if none found.
		"""
		candidates = self._generate_hint_candidates(hint)
		if not candidates:
			raise ValueError("EasyUNETLoader: Empty 'unet_hint' provided.")

		items = folder_paths.get_filename_list("diffusion_models") or []
		if not items:
			raise ValueError("EasyUNETLoader: No diffusion models found in the 'diffusion_models' list.")

		normalized_items: List[Tuple[str, str]] = []
		for item in items:
			normalized_items.append((item, item.replace("\\", "/").lower()))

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
					f"EasyUNETLoader: Multiple diffusion models matched by endswith for '{hint}'. "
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
					f"EasyUNETLoader: Multiple diffusion models matched by contains for '{hint}'. "
					f"Using first of {len(contains_matches)} matches: {contains_matches[0]}"
				)
			return contains_matches[0]

		raise ValueError(
			f"EasyUNETLoader: Could not resolve diffusion model from hint '{hint}'. "
			f"Checked {len(items)} available models."
		)

	def load_easy_unet(self, unet_hint, weight_dtype):
		model_options = {}
		if weight_dtype == "fp8_e4m3fn":
			model_options["dtype"] = torch.float8_e4m3fn
		elif weight_dtype == "fp8_e4m3fn_fast":
			model_options["dtype"] = torch.float8_e4m3fn
			model_options["fp8_optimizations"] = True
		elif weight_dtype == "fp8_e5m2":
			model_options["dtype"] = torch.float8_e5m2

		resolved_name = self._resolve_unet(unet_hint)
		unet_path = folder_paths.get_full_path("diffusion_models", resolved_name)
		model = comfy.sd.load_diffusion_model(unet_path, model_options=model_options)
		return (model, unet_path)


NODE_CLASS_MAPPINGS = {
	"EasyUNETLoader": EasyUNETLoader
}

NODE_DISPLAY_NAME_MAPPINGS = {
	"EasyUNETLoader": "Easy UNET Loader"
}


