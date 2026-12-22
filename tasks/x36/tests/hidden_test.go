package api

import (
	"net/http"
	"testing"
)

func TestIndependentDefaults(t *testing.T) {
	a, b := NewServerBuilder(), NewServerBuilder()
	for _, builder := range []*ServerBuilder{a, b} {
		if builder.customRoutes == nil || builder.middlewares == nil ||
			len(builder.customRoutes) != 0 || len(builder.middlewares) != 0 {
			t.Fatal("expected initialized empty collections")
		}
	}
	h := http.NewServeMux()
	if a.WithRoute("/test", h) != a || a.customRoutes["/test"] != h || len(b.customRoutes) != 0 {
		t.Fatal("route registration must be local to the builder")
	}
}
