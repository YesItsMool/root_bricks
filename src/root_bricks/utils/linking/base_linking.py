# src/root_bricks/utils/linking/base_linking.py

import logging

def link_base(backend: str, project_name: str):
    """Link Base frontend with the specified backend."""
    # No special linking required for the Base frontend with any backend
    logging.info(f"No special linking required for Base frontend with {backend} backend.")
