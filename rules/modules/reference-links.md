## Reference links

- Every link given as evidence for verification or evaluation carries a text fragment, `<url>#:~:text=<text>`, pointing at the exact passage that supports the claim, so Chrome scrolls to it and highlights it. A bare page link that makes the reader hunt for the section is not acceptable.
- Copy the fragment text verbatim from the page, including its own dashes and punctuation (the ASCII hyphen rule does not apply inside a fragment). Percent-encode spaces (`%20`) and the reserved characters `-` `&` `,` (`%2D` `%26` `%2C`).
- Keep the fragment short and unique on the page. For a long passage use `#:~:text=<start>,<end>`. For a phrase that repeats, add context: `#:~:text=<prefix>-,<text>,-<suffix>`.
- Verify the fragment text exists on the fetched page before handing out the link. If it cannot be verified, say so next to the link.
