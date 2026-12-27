# Release validation

- Executed the generated-fixture experiment with five ML models and two reference baselines, using three repeated measurements. Raw predictions, timing data, environment information, and split audit are included.
- Six automated tests passed (fixture integrity, packet construction, metric computation, prediction reconciliation, mock EVE alert parsing, mock UNSW CSV loading).
- Thirteen measured-data figures were generated and the 19-page PDF was rendered and visually inspected page by page.
- Public dataset files could not be acquired from this environment and Suricata was unavailable. The external-data workflow and genuine engine invocation remain unexecuted; mock tests do not establish their performance. No public dataset metrics or Suricata measurements are supplied.
- Resource measurements are specific to the execution environment, not the proposed Kali VM. Reproduction on another machine will change timing and memory measurements.
- Author attribution and license holder require review before publishing. The report should be presented as a preliminary controlled method study.
- `SHA256SUMS` lists the release files (excluding itself). Verify on Linux using `sha256sum -c SHA256SUMS` from the project root.
