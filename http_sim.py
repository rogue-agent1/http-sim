#!/usr/bin/env python3
"""HTTP protocol simulator (request/response, headers, methods) — zero-dep."""

class HTTPRequest:
    def __init__(self, method="GET", path="/", headers=None, body=""):
        self.method=method; self.path=path; self.headers=headers or {}; self.body=body
        self.headers.setdefault("Host","localhost")
    def serialize(self):
        lines=[f"{self.method} {self.path} HTTP/1.1"]
        for k,v in self.headers.items(): lines.append(f"{k}: {v}")
        if self.body: lines.append(f"Content-Length: {len(self.body)}")
        return "\r\n".join(lines)+"\r\n\r\n"+self.body

class HTTPResponse:
    def __init__(self, status=200, headers=None, body=""):
        self.status=status; self.headers=headers or {}; self.body=body
        self.reason={200:"OK",201:"Created",301:"Moved",400:"Bad Request",404:"Not Found",500:"Error"}.get(status,"Unknown")
    def serialize(self):
        lines=[f"HTTP/1.1 {self.status} {self.reason}"]
        self.headers["Content-Length"]=str(len(self.body))
        for k,v in self.headers.items(): lines.append(f"{k}: {v}")
        return "\r\n".join(lines)+"\r\n\r\n"+self.body

class HTTPServer:
    def __init__(self): self.routes={}
    def route(self, method, path, handler): self.routes[(method,path)]=handler
    def handle(self, request):
        handler=self.routes.get((request.method,request.path))
        if handler: return handler(request)
        return HTTPResponse(404,body=f"Not found: {request.path}")

if __name__=="__main__":
    server=HTTPServer()
    server.route("GET","/",lambda r:HTTPResponse(200,{"Content-Type":"text/html"},body="<h1>Welcome</h1>"))
    server.route("GET","/api/hello",lambda r:HTTPResponse(200,{"Content-Type":"application/json"},body='{"msg":"hello"}'))
    server.route("POST","/api/data",lambda r:HTTPResponse(201,body=f"Created: {r.body}"))
    tests=[HTTPRequest("GET","/"),HTTPRequest("GET","/api/hello"),
           HTTPRequest("POST","/api/data",{"Content-Type":"application/json"},'{"key":"value"}'),
           HTTPRequest("GET","/missing")]
    for req in tests:
        resp=server.handle(req)
        print(f"  {req.method} {req.path} -> {resp.status} {resp.reason}: {resp.body[:50]}")
