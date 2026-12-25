#!/usr/bin/env python3
"""Fetch the current sheet-happens job description from experts.afterquery.com.

Same approach as cipher-kit: read the exported Firebase authUser (`token`),
exchange its refresh token for a fresh ID token, then call the data-studio
tRPC endpoint with `Authorization: Bearer <id token>`.
"""
import json, sys, os, time, urllib.request, urllib.parse, urllib.error

DIR = os.path.dirname(os.path.abspath(__file__))
TOKEN_FILE = os.path.join(DIR, "token")
BASE = "https://experts.afterquery.com/api/studio-trpc"

def load_creds():
    d = json.load(open(TOKEN_FILE))
    entry = d[0] if isinstance(d, list) else d
    apikey = entry["fbase_key"].split(":")[2]
    refresh = entry["value"]["stsTokenManager"]["refreshToken"]
    return apikey, refresh

def mint_id_token(apikey, refresh):
    body = urllib.parse.urlencode({"grant_type": "refresh_token",
                                   "refresh_token": refresh}).encode()
    url = "https://securetoken.googleapis.com/v1/token?key=" + apikey
    try:
        out = json.load(urllib.request.urlopen(url, body, timeout=30))
    except urllib.error.HTTPError as e:
        sys.exit("token refresh FAILED %d: %s" % (e.code, e.read().decode()[:300]))
    tok = out.get("id_token")
    if not tok:
        sys.exit("token refresh returned no id_token: " + json.dumps(out)[:300])
    open(os.path.join(DIR, "idtoken.txt"), "w").write(tok)
    return tok

def trpc_query(proc, idtoken, args=None):
    if args is None:
        inp = {"0": {"json": None, "meta": {"values": ["undefined"], "v": 1}}}
    else:
        inp = {"0": {"json": args}}
    url = "%s/%s?batch=1&input=%s" % (BASE, proc, urllib.parse.quote(json.dumps(inp)))
    req = urllib.request.Request(url, headers={
        "authorization": "Bearer " + idtoken,
        "accept": "*/*",
        "content-type": "application/json",
    })
    try:
        raw = urllib.request.urlopen(req, timeout=60).read().decode()
    except urllib.error.HTTPError as e:
        sys.exit("API call FAILED %d: %s" % (e.code, e.read().decode()[:500]))
    data = json.loads(raw)
    return data[0]["result"]["data"]["json"]

def main():
    proc = sys.argv[1] if len(sys.argv) > 1 else "dataStudio.sheet-happens.host.desk"
    apikey, refresh = load_creds()
    idtoken = mint_id_token(apikey, refresh)
    sys.stderr.write("id token minted (%d bytes); calling %s\n" % (len(idtoken), proc))
    result = trpc_query(proc, idtoken)
    out_path = os.path.join(DIR, "job_description.json")
    json.dump(result, open(out_path, "w"), indent=2, ensure_ascii=False)
    sys.stderr.write("saved -> %s\n" % out_path)
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
