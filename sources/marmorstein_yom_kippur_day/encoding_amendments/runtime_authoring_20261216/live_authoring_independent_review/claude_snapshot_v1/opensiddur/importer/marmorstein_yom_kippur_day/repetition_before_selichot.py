"""Render the reviewed repetition continuation before the Shacharit Selichot."""

from functools import partial

from . import ROOT_URN
from .continuation import (
    current_recipe,
)
from .continuation import main as build_continuation
from .printed_reprises import (
    amend_documents,
    verified_initial_paths,
)
from .repetition import SERVICE_URN as PREVIOUS_SERVICE
from .repetition import source_witness
from .roundtrip import stage_cli

BATCH = "batches/repetition_s152_s205"
SERVICE_URN = ROOT_URN + "/shacharit/repetition_before_selichot"
SERVICE_STEM = "repetition_before_selichot_service"


def verified_initial_printings(source, project_directory, sources):
    batch = source / BATCH
    if not (batch / "encoding_recipe.json").is_file():
        return set()
    return verified_initial_paths(current_recipe(batch), project_directory, sources)


@stage_cli
def main(argv=None):
    return build_continuation(
        argv,
        batch_name=BATCH,
        service_urn=SERVICE_URN,
        service_stem=SERVICE_STEM,
        after=PREVIOUS_SERVICE,
        source_renderer=source_witness,
        document_amender=partial(amend_documents, service_stem=SERVICE_STEM),
    )


if __name__ == "__main__":
    raise SystemExit(main())
