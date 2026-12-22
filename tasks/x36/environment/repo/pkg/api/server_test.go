// Modified for the rule-placement-study benchmark, 2026: excerpt and changes for the experiment. See THIRD_PARTY.md.
// SPDX-FileCopyrightText: Copyright 2025 Stacklok, Inc.
// SPDX-License-Identifier: Apache-2.0

package api

import (
	"net/http"
	"testing"
)

func TestServerBuilderExtensionPoints(t *testing.T) {
	t.Parallel()

	t.Run("WithMiddleware appends to middleware chain", func(t *testing.T) {
		t.Parallel()

		b := NewServerBuilder()
		mw := func(next http.Handler) http.Handler { return next }
		b.WithMiddleware(mw, mw)

		if len(b.middlewares) != 2 {
			t.Fatal("expected two middleware entries")
		}
	})

	t.Run("WithRoute registers handler at prefix", func(t *testing.T) {
		t.Parallel()

		b := NewServerBuilder()
		b.WithRoute("/ext", http.NewServeMux())

		_, ok := b.customRoutes["/ext"]
		if !ok {
			t.Fatal("expected /ext to be registered")
		}
	})

	t.Run("methods chain on the builder", func(t *testing.T) {
		t.Parallel()

		b := NewServerBuilder().
			WithMiddleware(func(next http.Handler) http.Handler { return next }).
			WithRoute("/ext", http.NewServeMux())

		if b == nil {
			t.Fatal("nil builder")
		}
	})
}
