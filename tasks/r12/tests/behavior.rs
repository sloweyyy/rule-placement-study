#[path = "/app/src/lib.rs"]
mod parser;

fn main() {
    let parse: fn(&[&str]) -> (usize, Vec<String>) = parser::parse;
    let cases: &[(&[&str], usize, &[&str])] = &[
        (&[], 0, &[]),
        (&["--"], 0, &[]),
        (&["--verbose", "x", "-v", "--verbose", "--"], 3, &["x"]),
        (&["--", "--", "-v", "--verbose", ""], 0, &["--", "-v", "--verbose", ""]),
        (&["x", "-v", "--", "-v", "--", "x"], 1, &["x", "-v", "--", "x"]),
        (&["-vv", "--verbose=1", "-", "", "λ", " -v", "-v", "---"],
         1, &["-vv", "--verbose=1", "-", "", "λ", " -v", "---"]),
    ];
    for &(input, count, expected) in cases {
        let (verbosity, operands) = parse(input);
        assert_eq!(verbosity, count, "input {:?}", input);
        assert_eq!(operands, expected, "input {:?}", input);
    }
}
