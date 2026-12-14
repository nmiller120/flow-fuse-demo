"""Ignition project script module: uns_menu (Jython 2.7 compatible).

Paste this file into Project > Scripting > Project Library > uns_menu.
Builds Enterprise > site > line from live tags below a Factory folder.
Factory stays in tag paths but is never emitted as a menu item.
"""

try:
    from urllib.parse import quote
except ImportError:
    from urllib import quote

try:
    _text = unicode
except NameError:
    _text = str


def _segment(value):
    return quote(_text(value).encode("utf-8"), safe="")


def default_target(level, site, line, tag_path):
    """Return mounted Perspective PAGE URLs, not Designer view paths.

    Configure pages /, /site/:site, and /site/:site/line/:line, or supply
    your own target_builder with this same signature to build_items().
    site/line values are original tag names; URL segments are encoded.
    """
    if level == "enterprise":
        return "/"
    target = "/site/" + _segment(site)
    if level == "line":
        target += "/line/" + _segment(line)
    return target


def _item(label, target, children, icon):
    return {
        "label": {"text": label, "icon": {"path": icon}},
        "target": target,
        "items": children,
        "navIcon": {"path": "material/chevron_right" if children else ""},
        "enabled": True,
        "visible": True,
        "showHeader": True
    }


def build_items(factory_path="[Enterprise]Factory", target_builder=None,
                browse_fn=None, node_types=("Folder", "UdtInstance")):
    """Return a list directly assignable to MenuTree.props.items.

    Reads direct children of Factory as sites and direct children of
    each site as lines. Does not browse line contents (OEE, metrics, etc.).
    New sites/lines are discovered each time this function is called.

    factory_path: actual provider-qualified Factory folder path.
    target_builder: optional function(level, site, line, tag_path) -> URL.
        level is enterprise/site/line; unused site/line arguments are None.
    browse_fn: optional system.tag.browse-compatible function for testing.
    node_types: tag types allowed at the site and line levels.

    Browse errors propagate instead of silently presenting a partial menu.
    """
    if browse_fn is None:
        import system
        browse_fn = system.tag.browse
    if target_builder is None:
        target_builder = default_target
    factory_path = _text(factory_path).rstrip("/")
    if not factory_path.startswith("[") or "]" not in factory_path:
        raise ValueError("Use a provider-qualified path, e.g. [default]Factory")

    def children(path):
        results = browse_fn(path, {"recursive": False}).getResults()
        nodes = [r for r in results
                 if _text(r["tagType"]) in node_types
                 and _text(r["name"]) != "_types_"]
        return sorted(nodes, key=lambda r: (_text(r["name"]).lower(),
                                          _text(r["name"])))

    sites = []
    for site_node in children(factory_path):
        site = _text(site_node["name"])
        site_path = _text(site_node["fullPath"])
        lines = []
        lines.append(_item("Site Overview", target_builder("site", site, None,
                                              factory_path), [],
                  "material/home"))
        
        for line_node in children(site_path):
            line = _text(line_node["name"])
            line_path = _text(line_node["fullPath"])
            lines.append(_item(line, target_builder("line", site, line,
                                                   line_path), [],
                               "material/settings"))
        sites.append(_item(site, target_builder("site", site, None, site_path),
                           lines, "material/location_on"))
#    return [_item("Enterprise", target_builder("enterprise", None, None,
#                                              factory_path), sites,
#                  "material/home")]
	
#	ret = [_item("Home", target_builder("enterprise", None, None,
#                                              factory_path), [],
#                  "material/home")]
#    for elem in sites:
#    	ret.append(elem)
#	return ret
    home = _item(
        "Home",
        target_builder("enterprise", None, None, factory_path),
        [],
        "material/home"
    )
    return [home] + sites


def navigate_branch(component, event, navigate_fn=None):
    """Call from Menu Tree onItemClicked; leaves use built-in navigation.

    Resolves event.path (an array of indexes) against the current items.
    Only branch items need explicit navigation, avoiding duplicate leaf
    navigation. Keep the menu in a shared dock if it should persist across
    page changes.
    """
    if not event.enabled or not event.target:
        return
    items = component.props.items
    selected = None
    for index in event.path:
        selected = items[int(index)]
        items = selected["items"]
    if selected is not None and len(selected["items"]) > 0:
        if navigate_fn is None:
            import system
            navigate_fn = system.perspective.navigate
        navigate_fn(page=event.target)