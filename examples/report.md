# Custom header lets a caller add extra headers

This is a made-up report for trying the tool. It is not from a real person or project.

Tested with curl 8.23.0.

## Steps to reproduce

1. Pass `X-Test: one\r\nX-Other: two` to `CURLOPT_HTTPHEADER`.
2. Look at the request. `X-Other` was injected as its own header.
