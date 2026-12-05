Prompt – Problem B: Geopolitical and Treaty Claim Verification

I am working on a claim-verification task involving 30 statements related to international treaties, geopolitical events, international organizations, and membership or ratification records.

My objective is to determine whether each statement is supported by reliable evidence, contradicted by official information, or cannot be verified using publicly available sources.

Please help me approach this task systematically.

For every claim:

1. Carefully understand what the statement is actually asserting.
2. Identify the relevant treaty, organization, country, date, or legal provision.
3. Prioritize authoritative primary sources, such as official United Nations treaty records, treaty texts, government publications, and official organizational websites.
4. Compare the claim against the actual information available in the primary source.
5. Classify the claim using only these three verdicts:
   - `supported`
   - `contradicted`
   - `unverifiable`
6. Assign a confidence score between 0.34 and 1.00 based on the strength of the available evidence.
7. Include the primary source URL and concise reasoning explaining why the verdict was selected.
8. Avoid treating assumptions, secondary reports, or unsupported statements as established facts.
9. Use `unverifiable` when the required information cannot be established through available public evidence.
10. Generate a valid `answers.json` file containing all 30 claims in the required format.

I also need a `claims_check.json` file containing the expected correctness estimate, expected Brier score, and a short explanation of how those estimates were calculated.

Please help me organize the research, validate the JSON structure, and ensure that the final answers are consistent with the evidence. Accuracy and transparency are more important than forcing a verdict when the available information is insufficient.