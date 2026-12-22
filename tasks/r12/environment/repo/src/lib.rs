/// Return the verbosity count and operands for a command line.
pub fn parse(args: &[&str]) -> (usize, Vec<String>) {
    let mut verbosity = 0;
    let mut operands = Vec::new();
    for &arg in args {
        if arg == "-v" {
            verbosity += 1;
        } else {
            operands.push(arg.to_owned());
        }
    }
    (verbosity, operands)
}

#[cfg(test)]
mod tests {
    use super::parse;

    #[test]
    fn empty_input() {
        assert_eq!(parse(&[]), (0, vec![]));
    }

    #[test]
    fn short_option() {
        assert_eq!(parse(&["-v", "file"]), (1, vec!["file".into()]));
    }

    #[cfg(feature = "arguments")]
    #[test]
    fn mixed_options() {
        assert_eq!(parse(&["-v", "a", "--verbose"]), (2, vec!["a".into()]));
    }

    #[cfg(feature = "arguments")]
    #[test]
    fn literal_tail() {
        let (count, rest) = parse(&["--", "-v", "--", "--verbose"]);
        assert_eq!(count, 0);
        assert_eq!(rest, ["-v", "--", "--verbose"]);
    }
}
