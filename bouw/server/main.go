// Webserver van werkwijs.app. Doet hetzelfde als goStatic (bestanden, koppen uit headerConfig.json, http naar https),
// met een verschil: elk adres dat niet bestaat krijgt 404.html, met status 404. goStatic kan die pagina alleen met status 200 geven.
package main

import (
	"encoding/json"
	"log"
	"net/http"
	"os"
	"path"
	"strings"
	"time"
)

type regel struct {
	Path          string `json:"path"`
	FileExtension string `json:"fileExtension"`
	Headers       []struct{ Key, Value string }
}

// bestaat: een bestand, of een map met een index.html. Een map zonder index toont dus geen bestandenlijst.
func bestaat(site http.Dir, pad string) bool {
	if pad == "/404.html" {
		return false
	}
	f, err := site.Open(pad)
	if err != nil {
		return false
	}
	defer f.Close()
	info, err := f.Stat()
	if err != nil {
		return false
	}
	if !info.IsDir() {
		return true
	}
	index, err := site.Open(path.Join(pad, "index.html"))
	if err != nil {
		return false
	}
	index.Close()
	return true
}

func maak(map_ string, regels []regel, nietGevonden []byte) http.Handler {
	site := http.Dir(map_)
	bestanden := http.FileServer(site)
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Header.Get("X-Forwarded-Proto") == "http" {
			http.Redirect(w, r, "https://"+r.Host+r.RequestURI, http.StatusMovedPermanently)
			return
		}
		log.Println(r.Method, r.URL.Path)
		for _, c := range regels {
			if (c.FileExtension == "*" || path.Ext(r.URL.Path) == "."+c.FileExtension) && (c.Path == "*" || strings.HasPrefix(r.URL.Path, c.Path)) {
				for _, h := range c.Headers {
					w.Header().Set(h.Key, h.Value)
				}
			}
		}
		pad := path.Clean("/" + r.URL.Path)
		// /index.html hoort bij de map: de bestandsserver stuurt dat door.
		if bestaat(site, pad) {
			bestanden.ServeHTTP(w, r)
			return
		}
		// no-store: anders bewaart Cloudflare de 404 van een bestand dat even later wel bestaat.
		w.Header().Set("Cache-Control", "no-store")
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		w.WriteHeader(http.StatusNotFound)
		w.Write(nietGevonden)
	})
}

func main() {
	site, koppen, poort := "/srv/http", "/config/headerConfig.json", "8080"
	if len(os.Args) == 4 { // alleen voor lokaal testen
		site, koppen, poort = os.Args[1], os.Args[2], os.Args[3]
	}
	pagina, err := os.ReadFile(path.Join(site, "404.html"))
	if err != nil {
		log.Fatal(err)
	}
	ruw, err := os.ReadFile(koppen)
	if err != nil {
		log.Fatal(err)
	}
	var config struct{ Configs []regel }
	if err := json.Unmarshal(ruw, &config); err != nil || len(config.Configs) == 0 {
		log.Fatal("geen koppen in ", koppen, " ", err)
	}
	s := &http.Server{Addr: ":" + poort, Handler: maak(site, config.Configs, pagina), ReadHeaderTimeout: 10 * time.Second}
	log.Println("luistert op", s.Addr)
	log.Fatal(s.ListenAndServe())
}
