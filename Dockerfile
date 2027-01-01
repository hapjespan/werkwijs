FROM python:3-alpine AS bouw
COPY . /site/
RUN python3 /site/bouw/kop.py /site && cp -r /site /bron && python3 /site/bouw/snelheid.py /site && python3 /site/bouw/headers.py /site /config/headerConfig.json /bron && python3 /site/bouw/sitemap.py /site && rm -rf /site/bouw /site/Dockerfile /site/.dockerignore

FROM golang:1-alpine AS server
COPY bouw/server/main.go /src/main.go
RUN cd /src && CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /server main.go

FROM scratch
COPY --from=server /server /server
COPY --from=bouw /config/headerConfig.json /config/headerConfig.json
COPY --from=bouw /site/ /srv/http/
USER 65534
CMD ["/server"]
