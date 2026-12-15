# Issue run · Undo invoice archiving

Fictional project, draft-only scope. The captures are real browser observations of the [mockup](invoice.html), not a deployed product. Download the HTML and open it locally.

1. Read #42 and all comments. The second page confirms that Undo should stay visible until dismissal. Ask whether a failed restore should keep the action. The example owner chooses Retry and approves D2.
2. C1 needs an archive and restore flow. C2 needs dismissal to leave the invoice archived. C3 needs an error and retry. T1 handles normal state, T2 covers failure using the same UI after T1. A verifier checks the integrated result.
3. Click Archive, then Undo. Archive again and dismiss. Reset, select “Simulate one failed restore”, archive, undo and retry.
4. A fictional initial implementation dismissed the error. The correction keeps the retry action until success. Recheck the original flow after that change.

| Proof | What to inspect |
| --- | --- |
| [Archived](proof/archived.png) | The row is absent and Undo is available. |
| [Restored](proof/restored.png) | The same invoice returns. |
| [Failed restore](proof/retry.png) | The list stays empty with a visible Retry. |

**Example closeout.** The preview demonstrates C1–C3. The product still needs persistence tests, screenshots on its own revision and review. No live issue or PR was created. Next owner is the implementer.
