#!/usr/bin/env python3
"""Record the HTTP responses of an application and compare them before and after a refactoring.

Works with any stack, because it only talks HTTP. Needs Python 3.8+ and no packages.

  http_contract.py record <requests.json> <base-url> <output.json>
  http_contract.py compare <original-1.json> <original-2.json> <refactored.json> [--allowed <allowed.json>]

requests.json is a list, sent in order. Only "name", "method" and "path" are required:

  {"name": "login", "method": "POST", "path": "/login",
   "json": {"email": "a@b.test", "password": "x"},      body sent as JSON
   "raw": "{broken",                                    body sent as is, instead of "json"
   "headers": {"Authorization": "Bearer {{token}}"},    {{name}} works in path, headers and body
   "save": {"token": "data.token"}}                     keeps a value of the response for later requests

allowed.json maps the name of a request to the reason its difference is allowed. Allowed differences
are still printed, and one reason covers every difference of that request, so read them all. "compare" exits with 1 when there is a difference without a reason.
"""
import json
import re
import sys
import urllib.error
import urllib.request

HEADERS = ("Content-Type", "Location", "Allow", "WWW-Authenticate")
VARIES = "<varies>"


class KeepRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fill(value, saved):
    """Replace {{name}} with the values kept from earlier responses."""
    if isinstance(value, str):
        return re.sub(r"\{\{(\w+)\}\}", lambda m: str(saved.get(m.group(1), m.group(0))), value)
    if isinstance(value, list):
        return [fill(item, saved) for item in value]
    if isinstance(value, dict):
        return {key: fill(item, saved) for key, item in value.items()}
    return value


def pick(body, path):
    for part in path.split("."):
        try:
            body = body[int(part)] if isinstance(body, list) else body[part]
        except (KeyError, IndexError, TypeError, ValueError):
            return None
    return body


def send(opener, base, request):
    headers = dict(request.get("headers", {}))
    data = None
    if "raw" in request:
        data = request["raw"].encode()
    elif "json" in request:
        data = json.dumps(request["json"]).encode()
    if data is not None and not any(name.lower() == "content-type" for name in headers):
        headers["Content-Type"] = "application/json"
    call = urllib.request.Request(base + request["path"], data=data, method=request["method"], headers=headers)
    try:
        try:
            response = opener.open(call, timeout=30)
        except urllib.error.HTTPError as error:
            response = error
        text = response.read().decode("utf-8", "replace")
    except Exception as error:  # the application died, did not answer in time or cut the response short
        return {"status": "NO RESPONSE", "headers": {}, "body": type(error).__name__}
    try:
        body = json.loads(text)
    except ValueError:
        body = text
    found = {name: response.headers[name].replace(base, "") for name in HEADERS if response.headers[name]}
    return {"status": response.status, "headers": found, "body": body}


def record(requests_file, base, output):
    with open(requests_file, encoding="utf-8") as file:
        requests = json.load(file)
    names = [request["name"] for request in requests]
    repeated = sorted({name for name in names if names.count(name) > 1})
    if repeated:
        sys.exit("Request names must be unique: " + ", ".join(repeated))
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), KeepRedirects)
    base, saved, results = base.rstrip("/"), {}, []
    for original in requests:
        request = fill(original, saved)
        result = send(opener, base, request)
        for name, path in original.get("save", {}).items():
            value = pick(result["body"], path)
            if value is None:
                print(f"warning: '{path}' not found in the response of '{original['name']}'", file=sys.stderr)
            else:
                saved[name] = value
        results.append({"name": original["name"], "request": f"{original['method']} {original['path']}", **result})
    with open(output, "w", encoding="utf-8") as file:
        json.dump(results, file, ensure_ascii=False, indent=1)
    lost = [result["name"] for result in results if result["status"] == "NO RESPONSE"]
    print(f"{len(results)} requests recorded in {output}, {len(lost)} without response" + (": " + ", ".join(lost) if lost else ""))


def key(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False)


def ordered(value):
    if isinstance(value, list):
        return sorted((ordered(item) for item in value), key=key)
    if isinstance(value, dict):
        return {name: ordered(item) for name, item in value.items()}
    return value


def mask(first, second, new):
    """Hide from `first` and `new` only what already changed between the two runs of the original."""
    if first == second:
        return first, new
    if isinstance(first, dict) and isinstance(second, dict) and isinstance(new, dict):
        left, right = dict(first), dict(new)
        for name in first.keys() & second.keys() & new.keys():
            left[name], right[name] = mask(first[name], second[name], new[name])
        return left, right
    if isinstance(first, list) and isinstance(second, list) and isinstance(new, list):
        if ordered(first) == ordered(second):
            return ordered(first), ordered(new)
        if len(first) == len(second) == len(new):
            pairs = [mask(*items) for items in zip(first, second, new)]
            return [pair[0] for pair in pairs], [pair[1] for pair in pairs]
        return first, new
    # A value that varies still has to keep its type.
    return (VARIES, VARIES) if type(first) is type(second) is type(new) else (first, new)


def differences(old, new, path=""):
    if isinstance(old, dict) and isinstance(new, dict):
        for name in list(old) + [name for name in new if name not in old]:
            where = f"{path}.{name}" if path else str(name)
            if name not in new:
                yield where, old[name], "<absent>"
            elif name not in old:
                yield where, "<absent>", new[name]
            else:
                yield from differences(old[name], new[name], where)
    elif isinstance(old, list) and isinstance(new, list) and len(old) == len(new):
        if old != new and ordered(old) == ordered(new):
            yield path + " (same items, other order)", old, new
        else:
            for index, (left, right) in enumerate(zip(old, new)):
                yield from differences(left, right, f"{path}[{index}]")
    elif type(old) is not type(new) or old != new:
        yield path, old, new


def compare(files, allowed):
    first, second, new = files
    if not [r["name"] for r in first] == [r["name"] for r in second] == [r["name"] for r in new]:
        sys.exit("The three files must come from the same requests.json")
    if any(all(result["status"] == "NO RESPONSE" for result in run) for run in files):
        sys.exit("One of the files has no response at all: the application was not running")
    changed = regressions = 0
    fields = ("status", "headers", "body")
    for runs in zip(first, second, new):
        left, right = mask(*({name: run[name] for name in fields} for run in runs))
        found = list(differences(left, right))
        if not found:
            continue
        changed += 1
        name = runs[0]["name"]
        reason = str(allowed.get(name) or "").strip()
        regressions += not reason
        print(f"\n[{'ALLOWED: ' + reason if reason else 'NOT EXPLAINED'}] {name} | {runs[0]['request']}")
        for where, before, after in found:
            print(f"  {where}\n    before: {key(before)[:400]}\n    after:  {key(after)[:400]}")
    print(f"\n{len(first)} requests compared: {len(first) - changed} equal, "
          f"{changed - regressions} allowed, {regressions} not explained")
    unknown = sorted(set(allowed) - {result["name"] for result in first})
    if unknown:
        print("Reasons for requests that do not exist: " + ", ".join(unknown))
    return 1 if regressions or unknown else 0


def load(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def main(args):
    if len(args) == 4 and args[0] == "record":
        return record(*args[1:])
    if args[:1] == ["compare"] and (len(args) == 4 or (len(args) == 6 and args[4] == "--allowed")):
        return compare([load(path) for path in args[1:4]], load(args[5]) if len(args) == 6 else {})
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
