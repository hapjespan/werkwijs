FROM python:3-alpine AS bouw
COPY . /site/
RUN cp -r /site /bron && python3 /site/bouw/snelheid.py /site && python3 /site/bouw/headers.py /site /config/headerConfig.json /bron && python3 /site/bouw/sitemap.py /site && cp /site/llms.txt /site/llm.txt && rm -rf /site/bouw /site/Dockerfile /site/.dockerignore

FROM pierrezemb/gostatic
COPY --from=bouw /config/headerConfig.json /config/headerConfig.json
COPY --from=bouw /site/ /srv/http/
CMD ["-port","8080","-https-promote", "-enable-logging"]
