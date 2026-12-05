Prompt – Problem A: Company Record Reconciliation

I am working on a company record reconciliation problem where I need to identify matching records between two CSV files, each containing approximately 50,000 company records.

Both files contain fields such as record ID, company name, jurisdiction, city, address, incorporation date, and registry reference. The records may have differences in spelling, formatting, abbreviations, missing values, or other inconsistencies.

I want to build a reliable matching solution that can identify likely matches while maintaining a good balance between precision and recall.

Please help me develop a practical Python-based solution with the following requirements:

1. Explore the datasets and understand the quality and structure of the records.
2. Apply appropriate data cleaning and normalization techniques.
3. Use efficient fuzzy matching and candidate generation to reduce unnecessary comparisons.
4. Consider multiple company attributes instead of depending only on company names.
5. Avoid incorrect matches by using suitable similarity thresholds and confidence margins.
6. Ensure that each record is matched at most once.
7. Optimize the implementation to run within 90 seconds using a single CPU core.
8. Make sure the solution works on Linux without requiring an internet connection.
9. Generate the final `matches.csv` file with exactly two columns, without a header.
10. Provide a reproducible execution script, dependency list, setup instructions, and a method to evaluate the results using the supplied sample key.

Please explain the implementation step by step, help me test different matching parameters, and prioritize accuracy, execution speed, and reproducibility. I also want to understand the reasoning behind the matching approach so I can explain my solution during an interview.