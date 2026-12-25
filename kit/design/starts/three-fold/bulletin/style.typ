// Laid over the design. Every look is a label.
#show <heading>: set text(size: 1.5 * size, fill: colors.accent)
#show <section>: set text(fill: colors.accent)
#show <label>: it => text(fill: colors.accent, it)
