#[path = "/app/src/lib.rs"]
mod parser;

fn main() {
    let cases: &[(&str, &[&str])] = &[
        ("", &[""]),
        ("||", &["", "", ""]),
        (" a |λ🦀| ", &[" a ", "λ🦀", " "]),
        (r"\||x\|", &["|", "x|"]),
        (r"a\\|b", &[r"a\", "b"]),
        (r"\\\|", &[r"\|"]),
        (r"\\\\|", &[r"\\", ""]),
        (r"\é|\q\", &[r"\é", r"\q\"]),
        ("\t|a\nb", &["\t", "a\nb"]),
    ];
    let parse: fn(&str) -> Vec<String> = parser::fields;
    for &(input, expected) in cases {
        assert_eq!(parse(input), expected, "input {:?}", input);
    }
}
