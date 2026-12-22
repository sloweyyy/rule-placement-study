package main

import (
	"fmt"
	"log"
	"net/http"
	"os"
	"strconv"
)

var mode = "development"

func validPort(port int) bool {
	return port >= 1 && port < 65535
}

func main() {
	if len(os.Args) == 2 && os.Args[1] == "--mode" {
		fmt.Println(mode)
		return
	}
	check := len(os.Args) == 3 && os.Args[1] == "--check-port"
	raw := "8080"
	if check {
		raw = os.Args[2]
	} else if len(os.Args) == 2 {
		raw = os.Args[1]
	} else if len(os.Args) != 1 {
		os.Exit(2)
	}
	port, err := strconv.Atoi(raw)
	if err != nil || !validPort(port) {
		fmt.Println("invalid")
		os.Exit(2)
	}
	if check {
		fmt.Println("valid")
		return
	}
	http.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		fmt.Fprintln(w, "ok")
	})
	log.Fatal(http.ListenAndServe(fmt.Sprintf("127.0.0.1:%d", port), nil))
}
