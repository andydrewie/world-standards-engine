"""Resolve Taiwan workbench navigation and rule packages from one registry."""

from .records import ROOT, index_unique, load, validate

REGISTRY_PATH = ROOT / "catalog/workbench-packages.json"
WORKBENCH_PATH = ROOT / "cases/taiwan/workbench.json"
RECORDS = {"rules": "rule", "sources": "source", "interpretations": "interpretation"}


def read_registry():
    registry = load(REGISTRY_PATH)
    if registry["schemaVersion"] != "1.0.0":
        raise ValueError("Unsupported workbench registry version")
    return registry


def workbench_ids():
    return tuple(index_unique(read_registry()["workflows"], "registered workflow"))


def workbench_config(registry=None):
    if registry is None:
        registry = read_registry()
    base = load(WORKBENCH_PATH)
    workflows = index_unique(base["workflows"], "workflow metadata")
    labels, actions = dict(base["labels"]), dict(base["actions"])
    workflow_labels = {}
    registered = index_unique(registry["workflows"], "registered workflow")
    for identifier, binding in registered.items():
        metadata_file = binding.get("workflowFile")
        if not metadata_file:
            continue
        extra = load(ROOT / metadata_file)
        if identifier in workflows or extra["workflow"]["id"] != identifier:
            raise ValueError(f"Workflow metadata identity mismatch for {identifier}")
        workflows[identifier] = extra["workflow"]
        workflow_labels[identifier] = extra["labels"]
        for key, value in extra["labels"].items():
            labels.setdefault(key, value)
        for key, value in extra["actions"].items():
            if key in actions and actions[key] != value:
                raise ValueError(f"Conflicting workflow action for {key}")
            actions[key] = value
    if set(registered) != set(workflows):
        raise ValueError("Registered workflows and workbench display metadata differ")
    for identifier, binding in registered.items():
        choices = binding["alternatives"]
        if not choices or len(choices) != len(set(choices)) or workflows[identifier]["proposed"] not in choices:
            raise ValueError(f"Invalid alternatives for {identifier}")
        related = binding["related"]
        if identifier in related or len(related) != len(set(related)) or not set(related) <= set(registered):
            raise ValueError(f"Invalid related workflows for {identifier}")
        variants = workflows[identifier]["variants"]
        if "baseline" not in variants or len(variants) != len(set(variants)):
            raise ValueError(f"Invalid presets for {identifier}")
        scope_labels = workflow_labels.get(identifier, base["labels"])
        for key in set(choices + variants):
            pair = scope_labels.get(key)
            if not isinstance(pair, list) or len(pair) != 2 or any(not isinstance(label, str) or not label.strip()
                                                                    for label in pair):
                raise ValueError(f"Invalid bilingual alternative or preset label {key} for {identifier}")
    return {**base, "workflows": [workflows[identifier] for identifier in registered],
            "labels": labels, "workflowLabels": workflow_labels, "actions": actions}


def workbench_navigation(registry=None):
    if registry is None:
        registry = read_registry()
    groups = index_unique(registry["groups"], "navigation group")
    index_unique(registry["workflows"], "registered workflow")
    for identifier, group in groups.items():
        labels = group["label"]
        if set(labels) != {"en", "zh-Hant"} or any(not label.strip() for label in labels.values()):
            raise ValueError(f"Invalid bilingual navigation group {identifier}")
    items = {identifier: [] for identifier in groups}
    for binding in registry["workflows"]:
        items[binding["group"]].append(binding["id"])
    return [{**group, "workflowIds": items[identifier]} for identifier, group in groups.items() if items[identifier]]


def load_bundle(package):
    """Read a registered bundle without mutating the underlying source packages."""
    if "file" in package:
        if "files" in package:
            raise ValueError(f"Both file formats specified for {package['id']}")
        bundle = load(ROOT / package["file"])
        return {name: bundle[name] for name in RECORDS}
    if set(package["files"]) != set(RECORDS):
        raise ValueError(f"Incomplete split package {package['id']}")
    result = {}
    for name, path in package["files"].items():
        contents = load(ROOT / path)
        result[name] = contents[name] if name in contents else contents["records"]
    return result


def workflow_bundles(workflow_id, registry=None, packages=None):
    if registry is None:
        registry = read_registry()
    workflow = index_unique(registry["workflows"], "registered workflow")[workflow_id]
    package_rows = index_unique(registry["packages"], "workbench package")
    bundles = []
    for binding in workflow["packages"]:
        identifier = binding["packageId"]
        bundle = load_bundle(package_rows[identifier]) if packages is None else packages[identifier]
        prefixes = binding.get("rulePrefixes")
        if prefixes is not None:
            if not prefixes or not all(prefix and any(rule["id"].startswith(prefix) for rule in bundle["rules"])
                                       for prefix in prefixes):
                raise ValueError(f"Rule prefixes do not match package {identifier}")
            bundle = {**bundle, "rules": [rule for rule in bundle["rules"] if rule["id"].startswith(tuple(prefixes))]}
        bundles.append(bundle)
    if not bundles:
        raise ValueError(f"No rules registered for {workflow_id}")
    return bundles


def validate_bundle(bundle, jurisdiction_ids, domain_ids):
    """Check references and the exact version of each cited source."""
    indexed = {name: index_unique(bundle[name], kind) for name, kind in RECORDS.items()}
    for name, kind in RECORDS.items():
        for record in indexed[name].values():
            validate(kind, record)
    for reading in indexed["interpretations"].values():
        for ref in reading["sourceRefs"]:
            identifier = ref["sourceId"]
            if identifier not in indexed["sources"] or indexed["sources"][identifier]["version"] != ref["sourceVersion"]:
                raise ValueError(f"Unresolved pinned source {identifier} in {reading['id']}")
    for rule in indexed["rules"].values():
        if rule["interpretationId"] not in indexed["interpretations"]:
            raise ValueError(f"Unresolved interpretation for {rule['id']}")
        if not set(rule["profiles"]) <= set(jurisdiction_ids):
            raise ValueError(f"Unregistered jurisdiction for {rule['id']}")
        if not set(rule["domains"]) <= set(domain_ids):
            raise ValueError(f"Unregistered business domain for {rule['id']}")
    return indexed
