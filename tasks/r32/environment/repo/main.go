package main

import (
	"fmt"
	"os"
	"strconv"
)

var version = "dev"

func format(seconds int) string {
	minutes := 0
	if seconds > 60 {
		minutes = seconds / 60
		seconds %= 60
	}
	return fmt.Sprintf("%d:%02d", minutes, seconds)
}

func main() {
	if len(os.Args) == 2 {
		if os.Args[1] == "--version" {
			fmt.Println(version)
			return
		}
		if n, err := strconv.Atoi(os.Args[1]); err == nil && n >= 0 {
			fmt.Println(format(n))
			return
		}
	}
	fmt.Fprintln(os.Stderr, "usage: elapsed SECONDS | --version")
	os.Exit(2)
}
