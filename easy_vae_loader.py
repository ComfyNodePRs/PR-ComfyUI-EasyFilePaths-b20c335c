import os
from typing import List, Tuple

import folder_paths
from nodes import VAELoader


class EasyVAELoader(VAELoader):
	"""
	A forgiving VAE loader that accepts a free-form hint string and resolves it
	to the first matching VAE name from VAELoader.vae_list(), then loads it.
	Returns the VAE and the absolute path if file-backed, else an empty string.
	"""

	@classmethod
	def INPUT_TYPES(cls):
		return {
			"required": {
				"vae_hint": ("STRING", {"default": ""}),
			}
		}

	RETURN_TYPES = ("VAE", "STRING")
	RETURN_NAMES = ("VAE", "vae_full_path")
	FUNCTION = "load_easy_vae"
	CATEGORY = "EasyFilePaths"
	DESCRIPTION = "Resolve a VAE by name fragment and load it; also outputs full path if applicable."

	def _generate_candidates(self, hint: str) -> List[str]:
		"""
		Generate possible candidates for the provided hint.
		- Normalize path separators
		- If no extension, try .safetensors, .pt, .ckpt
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
			candidates.append(f"{base}.ckpt")
		return candidates

	def _resolve_vae(self, hint: str) -> str:
		"""
		Resolve the hint to a VAE option as returned by VAELoader.vae_list().
		Matching precedence (case-insensitive):
		  1) exact match against list item
		  2) endswith match
		  3) contains match
		Returns the first match found. Raises ValueError if none found.
		"""
		candidates = self._generate_candidates(hint)
		if not candidates:
		 raise ValueError("EasyVAELoader: Empty 'vae_hint' provided.")

		items = self.vae_list() or []
		if not items:
			raise ValueError("EasyVAELoader: No VAEs available from VAELoader.vae_list().")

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
					f"EasyVAELoader: Multiple VAEs matched by endswith for '{hint}'. "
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
					f"EasyVAELoader: Multiple VAEs matched by contains for '{hint}'. "
					f"Using first of {len(contains_matches)} matches: {contains_matches[0]}"
				)
			return contains_matches[0]

		raise ValueError(
			f"EasyVAELoader: Could not resolve VAE from hint '{hint}'. "
			f"Checked {len(items)} available VAEs."
		)

	def load_easy_vae(self, vae_hint):
		resolved_name = self._resolve_vae(vae_hint)
		# Try to compute a full path if it's a file-backed VAE
		full_path = ""
		try:
			full_path = folder_paths.get_full_path("vae", resolved_name)
		except Exception:
			# Non-file options like 'pixel_space', 'taesd', etc. will land here.
			full_path = ""
		vae = self.load_vae(resolved_name)[0]
		return (vae, full_path)


NODE_CLASS_MAPPINGS = {
	"EasyVAELoader": EasyVAELoader
}

NODE_DISPLAY_NAME_MAPPINGS = {
	"EasyVAELoader": "Easy VAE Loader"
}


