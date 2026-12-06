"""Custom exceptions, so failures in each stage are easy to identify."""


class BanksETLError(Exception):
    """Base class for all errors raised by the pipeline."""


class ExtractionError(BanksETLError):
    """The page could not be downloaded or the table could not be parsed."""


class DataValidationError(BanksETLError):
    """The data does not match the expected schema or values."""
