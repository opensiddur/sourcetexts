"""Derive paired documentary occurrences without duplicating canonical providers.

The pure works remain the reusable sources. These structural renditions retain
verified words and source semantics, adding only local roles and navigation.
"""

from copy import deepcopy

from lxml import etree

from opensiddur.importer.scan.authoring import XML

from . import PROJECTS
from .continuation import source_instruction
from .shacharit_close import NS, T


def documentary_rows(recipe, sources, project_directory, *, service_urn):
    """Return structural row documents, their service recipe and audit members.

    An external parallel call must use the same target in both witnesses. A
    physical paragraph may contain several independently referenced prayer parts
    and speaker changes; joining their target names by position loses that
    contract. Here the row is the occurrence, and its words remain traceable to
    the unchanged pure work and its source-span recipe.
    """
    selected = deepcopy(recipe)
    units = {unit["stem"]: unit for unit in recipe["units"]}
    targets = {}
    membership = {}
    part_specs = {}
    for item in recipe["order"]:
        unit = units[item["key"]]
        for lang, segments in unit["languages"].items():
            for segment in segments:
                targets[(lang, segment["corresp"])] = (
                    service_urn
                    + "/rows/"
                    + unit["stem"]
                    + "/row_"
                    + str(segment["paragraph"])
                )
        for span in item["ranges"]:
            for lang in span["witnesses"]:
                parts = [
                    part
                    for part in span["parts"]
                    if lang in part.get("witnesses", span["witnesses"])
                ]
                if not parts:
                    continue
                rows = {targets[(lang, part["target"])] for part in parts}
                if len(rows) != 1:
                    raise ValueError(
                        "A documentary occurrence must be one complete source row"
                    )
                row = rows.pop()
                identities = [part["target"] for part in parts]
                expected = [
                    segment["corresp"]
                    for segment in unit["languages"][lang]
                    if targets[(lang, segment["corresp"])] == row
                ]
                if identities != expected:
                    raise ValueError(
                        "A documentary row must preserve every source part in order"
                    )
                previous = membership.setdefault((lang, item["key"], row), identities)
                if previous != identities:
                    raise ValueError(
                        "Repeated documentary rows must preserve exact membership"
                    )
                for part in parts:
                    key = (lang, part["target"])
                    previous = part_specs.setdefault(key, part)
                    if previous != part:
                        raise ValueError(
                            "Different local directions require separate occurrences"
                        )
    documents, derived, records = [], {}, []
    for stem in dict.fromkeys(item["key"] for item in recipe["order"]):
        unit = units[stem]
        row_stem = stem + "_service_rows"
        context = service_urn + "/rows/" + stem
        descriptor = {"stem": row_stem, "urn": context, "languages": {}}
        for lang in unit["languages"]:
            root = deepcopy(sources[(lang, stem)])
            root.find(
                T + "teiHeader/" + T + "fileDesc/" + T + "publicationStmt/" + T + "idno"
            ).text = context + "@" + PROJECTS[lang]
            section = root.find(T + "text/" + T + "body/" + T + "div")
            row_nodes = {}
            for segment in unit["languages"][lang]:
                identity = segment["corresp"]
                markers = root.xpath(
                    "//tei:milestone[@corresp=$identity]",
                    namespaces=NS,
                    identity=identity,
                )
                if len(markers) != 1:
                    raise ValueError("A documentary part needs one exact source marker")
                marker = markers[0]
                container = next(
                    (
                        node
                        for node in marker.iterancestors()
                        if node.tag in {T + "p", T + "l"}
                    ),
                    None,
                )
                if container is None or marker.getparent() is not container:
                    raise ValueError(
                        "A documentary part must start directly in its source row"
                    )
                row = targets[(lang, identity)]
                if row in row_nodes and row_nodes[row] is not container:
                    raise ValueError(
                        "A source row cannot span distinct printed containers"
                    )
                row_nodes[row] = container
                part = part_specs.get((lang, identity))
                if part is None:
                    raise ValueError(
                        "A service rendition must not include uncalled source parts"
                    )
                following = list(container)[container.index(marker) + 1 :]
                content = next(
                    (node for node in following if node.tag == T + "seg"), None
                )
                if content is None or any(
                    node.tag == T + "milestone" and node.get("unit") == "prayer-part"
                    for node in following[: following.index(content)]
                ):
                    raise ValueError(
                        "A documentary part needs its exact source content span"
                    )
                role = part.get("role_by_language", {}).get(lang, part.get("role"))
                if role:
                    content.set("ana", role)
                holder = etree.Element(T + "div")
                for instruction in part.get("instructions", []):
                    instruction = deepcopy(instruction)
                    # A printed role caption is local documentary wording, not
                    # a project-wide replacement definition for every speaker.
                    if instruction.get("corresp", "").startswith(
                        "urn:x-opensiddur:instruction:role/"
                    ):
                        instruction.pop("corresp")
                    if instruction.get("reference"):
                        instruction["reference_occurrence"] = targets[
                            (lang, instruction["reference"])
                        ]
                    source_instruction(holder, instruction, lang)
                for note in list(holder):
                    content.addprevious(note)
                for instruction in reversed(part.get("instructions_after", [])):
                    instruction = deepcopy(instruction)
                    # A printed role caption is local documentary wording, not
                    # a project-wide replacement definition for every speaker.
                    if instruction.get("corresp", "").startswith(
                        "urn:x-opensiddur:instruction:role/"
                    ):
                        instruction.pop("corresp")
                    if instruction.get("reference"):
                        instruction["reference_occurrence"] = targets[
                            (lang, instruction["reference"])
                        ]
                    holder = etree.Element(T + "div")
                    source_instruction(holder, instruction, lang)
                    for note in reversed(list(holder)):
                        content.addnext(note)
            # No canonical or pure-source occurrence in a structural view is a
            # second provider. Biblical reference contexts stay language-local.
            for number, node in enumerate(root.xpath("//*[@corresp]")):
                if node.tag == T + "milestone" and node.get("unit") in {
                    "chapter",
                    "verse",
                    "half-verse",
                    "verse-part",
                }:
                    node.set(
                        "corresp", context + "/" + lang + "/quotation_" + str(number)
                    )
                elif node.get("corresp", "").startswith("urn:x-opensiddur:text:"):
                    node.attrib.pop("corresp")
            section.set("corresp", context)
            ids = {
                node.get(XML + "id"): "documentary_row_" + node.get(XML + "id")
                for node in root.xpath("//*[@xml:id]")
            }
            for node in root.iter():
                if node.get(XML + "id"):
                    node.set(XML + "id", ids[node.get(XML + "id")])
                for attribute in ("target", "targetEnd"):
                    if node.get(attribute):
                        node.set(
                            attribute,
                            " ".join(
                                "#" + ids[token[1:]]
                                if token.startswith("#") and token[1:] in ids
                                else token
                                for token in node.get(attribute).split()
                            ),
                        )
            used = set()
            for row, container in row_nodes.items():
                if id(container) in used:
                    raise ValueError(
                        "Two row identities cannot claim the same source container"
                    )
                used.add(id(container))
                wrapper = etree.Element(
                    T + ("lg" if container.tag == T + "l" else "div"), corresp=row
                )
                container.addprevious(wrapper)
                wrapper.append(container)
                descriptor["languages"].setdefault(lang, []).append(
                    {
                        "corresp": row,
                        "paragraph": len(descriptor["languages"].get(lang, [])) + 1,
                    }
                )
                records.append(
                    {
                        "language": lang,
                        "pure_source": stem,
                        "row": row,
                        "members": membership[(lang, stem, row)],
                    }
                )
            derived[(lang, row_stem)] = root
            documents.append(
                (project_directory / PROJECTS[lang] / (row_stem + ".xml"), root)
            )
        selected["units"].append(descriptor)
    for item in selected["order"]:
        old_key = item["key"]
        item["key"] = old_key + "_service_rows"
        item["prose_range"] = False
        item["poetry_wrapper"] = []
        item.pop("align_parts", None)
        for span in item["ranges"]:
            row_targets = {
                targets[(lang, part["target"])]
                for part in span["parts"]
                for lang in part.get("witnesses", span["witnesses"])
            }
            if len(row_targets) != 1:
                raise ValueError(
                    "Parallel witnesses must select the same documentary row"
                )
            span["target"] = row_targets.pop()
            span["parts"] = [{"target": span["target"], "witnesses": span["witnesses"]}]
        for instruction in item.get("instructions", []):
            if instruction.get("before_target"):
                mapping = {
                    targets[(lang, instruction["before_target"])]
                    for lang in instruction["witnesses"]
                }
                if len(mapping) != 1:
                    raise ValueError("Ambiguous documentary instruction placement")
                instruction["before_target"] = mapping.pop()
    return documents, derived, selected, records
