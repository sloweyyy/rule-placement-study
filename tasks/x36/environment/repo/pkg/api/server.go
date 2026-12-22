// Modified for the rule-placement-study benchmark, 2026: excerpt and changes for the experiment. See THIRD_PARTY.md.
// SPDX-FileCopyrightText: Copyright 2025 Stacklok, Inc.
// SPDX-License-Identifier: Apache-2.0

// Package api contains the REST API for ToolHive.
package api

import "net/http"

// ServerBuilder provides a fluent interface for building and configuring the API server
type ServerBuilder struct {
	middlewares  []func(http.Handler) http.Handler
	customRoutes map[string]http.Handler
}

// NewServerBuilder creates a new ServerBuilder with default configuration
func NewServerBuilder() *ServerBuilder {
	return &ServerBuilder{
		middlewares:  make([]func(http.Handler) http.Handler, 0),
		customRoutes: nil,
	}
}

// WithMiddleware appends HTTP middleware that runs after the default middleware
// stack (request-ID, body-size limit, headers, update-check, Origin validation,
// JSON content-type enforcement, auth) and before route handlers. Part of the
// route handlers. Part of the ApplyServerExtensions extension point — used by
// downstream consumers to inject custom authentication or request-scoping
// middleware into the API server.
//
// Public extension API. Do not remove based on deadcode analysis alone:
// callers may live in repositories that are not visible to this module's
// analyzer. The test in server_test.go intentionally exercises this method
// to keep it reachable.
func (b *ServerBuilder) WithMiddleware(mw ...func(http.Handler) http.Handler) *ServerBuilder {
	b.middlewares = append(b.middlewares, mw...)
	return b
}

// WithRoute mounts a sub-router at the given prefix. The caller is responsible
// for any per-route timeout middleware. Part of the ApplyServerExtensions
// extension point — used by downstream consumers to add API surface alongside
// the built-in routes.
//
// Public extension API. Do not remove based on deadcode analysis alone:
// callers may live in repositories that are not visible to this module's
// analyzer. The test in server_test.go intentionally exercises this method
// to keep it reachable.
func (b *ServerBuilder) WithRoute(prefix string, handler http.Handler) *ServerBuilder {
	b.customRoutes[prefix] = handler
	return b
}
