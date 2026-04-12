Use Gemini to research a topic, then Claude synthesizes the findings with its own judgment.

## Instructions

1. Parse the research topic from $ARGUMENTS.
   If no arguments, ask: "What should Gemini research?"

2. Call `gemini_prompt` with:
   - `model`: `flash` (fast enough for research)
   - `prompt`: Build this prompt:
     ```
     Research the following topic thoroughly:

     TOPIC: [user's topic]

     Output format:
     ## Key Findings (5-7 bullets)
     ## Pros
     ## Cons
     ## Alternatives (if applicable)
     ## Recommendation (one paragraph)

     Be factual. Cite specific tools, versions, or numbers where possible.
     ```

3. After receiving Gemini's response, add your own synthesis:
   - Do you agree with Gemini's recommendation?
   - What did Gemini miss?
   - What's your recommendation on top of Gemini's findings?

   Label your section clearly: **"Claude's take:"**

## Examples

```
/gemini-research Next.js vs Remix for a small SaaS
/gemini-research self-hosting Postgres vs using Supabase
/gemini-research best CI/CD for a solo developer
```

<!-- github.com/ankitdotgg/making-gemini-useful-with-claude -->
