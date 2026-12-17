"""Source-tree selectors independent of inline Divine Name annotation wrappers."""

from copy import deepcopy

from lxml import etree

from .authoring import TEI, J

NS = {"tei": TEI, "j": J}
NAME = "{" + J + "}divineName"


class SourceSelectors:
    """A per-operation, read-only structural view of the current source tree.

    Name annotation is transparent to source metadata. The projection retains
    every other element and attribute, and maps its nodes back to the actual
    current elements. It is never an old snapshot or a global mutable cache.
    """

    def __init__(self, root):
        self.view = deepcopy(root)
        self.actual = dict(zip(self.view.iter(), root.iter(), strict=True))
        self.projected = {actual: view for view, actual in self.actual.items()}
        etree.strip_tags(self.view, NAME)

    def select(self, binding):
        selector = binding.get("xpath")
        if not isinstance(selector, str) or not selector.startswith("/tei:TEI/"):
            raise ValueError("Metadata binding requires an absolute source XPath")
        nodes = self.view.xpath(selector, namespaces=NS)
        if len(nodes) != 1 or not isinstance(nodes[0], etree._Element):
            raise ValueError("Metadata selector is missing or ambiguous: " + selector)
        return self.actual[nodes[0]]

    def path_for(self, node):
        """Describe a current element in the same portable authoring coordinates."""
        if node.tag == NAME or node not in self.projected:
            raise ValueError(
                "A source selector cannot address a Name wrapper or foreign tree"
            )
        projected = self.projected[node]
        parts = []
        while projected is not None:
            qname = etree.QName(projected)
            prefixes = {uri: prefix for prefix, uri in NS.items()}
            if qname.namespace not in prefixes:
                raise ValueError("Unsupported source selector namespace")
            stem = prefixes[qname.namespace] + ":" + qname.localname
            parent = projected.getparent()
            if parent is not None:
                siblings = [n for n in parent if n.tag == projected.tag]
                if len(siblings) > 1:
                    stem += "[" + str(siblings.index(projected) + 1) + "]"
            parts.append(stem)
            projected = parent
        return "/" + "/".join(reversed(parts))
