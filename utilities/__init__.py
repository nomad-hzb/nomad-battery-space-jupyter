"""Shared utilities for NOMAD sample registration notebooks."""

# Re-export constants (UI components, column definitions)
from .constants import (
    SPINNER_HTML,
    COMMON_CSS,
    SHAPE_COLUMNS,
    PRODUCT_INFO_COLUMNS,
    VOLUME_AND_WEIGHTS_COLUMNS,
    BS_ASSEMBLY_PACKAGE,
    BS_COMPONENTS_PACKAGE,
    GEOMETRY_PACKAGE,
    DASHBOARD_WIDTH,
)

# Re-export from api_calls (API client and utility functions)
from .api_calls import (
    NOMADAPIClient,
    clean_text,
    normalize_value,
    normalize_sample_id,
    coerce_value,
    make_row_by_key,
    wait_for_sample_ids,
    resolve_name_to_reference,
    resolve_reference_to_name,
    resolve_reference_to_label,
)

# Re-export from help_functions (generic helper functions)
from .help_functions import (
    extract_grid_frame,
    validate_row,
    render_status,
)

__all__ = [
    # UI
    'SPINNER_HTML',
    'COMMON_CSS',
    # Schema packages
    'BS_ASSEMBLY_PACKAGE',
    'BS_COMPONENTS_PACKAGE',
    'GEOMETRY_PACKAGE',
    # Column definitions
    'SHAPE_COLUMNS',
    'PRODUCT_INFO_COLUMNS',
    'VOLUME_AND_WEIGHTS_COLUMNS',
    'DASHBOARD_WIDTH',
    # API client
    'NOMADAPIClient',
    # API utilities
    'clean_text',
    'normalize_value',
    'normalize_sample_id',
    'coerce_value',
    'make_row_by_key',
    'wait_for_sample_ids',
    'resolve_name_to_reference',
    'resolve_reference_to_name',
    'resolve_reference_to_label',
    # Grid & validation
    'extract_grid_frame',
    'validate_row',
    'render_status',
]
