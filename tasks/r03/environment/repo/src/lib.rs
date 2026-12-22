/// Decode one record into its fields.
pub fn fields(record: &str) -> Vec<String> {
    record.split('|').map(str::to_owned).collect()
}

#[cfg(test)]
mod tests {
    use super::fields;

    #[test]
    fn plain_fields() {
        assert_eq!(fields("|a||"), ["", "a", "", ""]);
    }

    #[test]
    fn embedded_pipe() {
        assert_eq!(fields(r"a\|b|c"), ["a|b", "c"]);
    }

    #[cfg(feature = "extended")]
    #[test]
    fn escaped_backslash() {
        assert_eq!(fields(r"a\\|b"), [r"a\", "b"]);
    }

    #[cfg(feature = "extended")]
    #[test]
    fn literal_backslashes() {
        assert_eq!(fields("λ\\x|\\ "), ["λ\\x", "\\ "]);
    }
}
