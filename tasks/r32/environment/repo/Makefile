VERSION := 1.3.0

.PHONY: build
build: export ELAPSED_TARGET := build
build:
	go build -ldflags "-X main.version=$(VERSION)" -o elapsed .
