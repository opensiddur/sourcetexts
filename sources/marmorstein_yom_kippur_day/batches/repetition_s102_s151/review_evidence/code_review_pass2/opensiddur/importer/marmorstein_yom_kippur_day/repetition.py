"""Render the reviewed first Shacharit repetition installment."""

from . import ROOT_URN
from .continuation import SERVICE_URN as PREVIOUS_SERVICE
from .continuation import main as build_continuation

BATCH = "batches/repetition_s102_s151"
SERVICE_URN = ROOT_URN + "/shacharit/repetition_opening"


def main(argv=None):
    return build_continuation(
        argv,
        batch_name=BATCH,
        service_urn=SERVICE_URN,
        service_stem="repetition_opening_service",
        after=PREVIOUS_SERVICE,
    )


if __name__ == "__main__":
    raise SystemExit(main())
