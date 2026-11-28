# Security

Submissions are untrusted code. The design assumes some will be hostile:

- **Pull requests run** in `check-submission.yml`, which has a read-only token and no secrets. The
  submission itself runs only inside the sandbox container: `--network none`, a read-only root,
  `--cap-drop ALL`, `no-new-privileges`, user `nobody`, and memory, CPU and pid caps. Only the inputs
  and an output directory are mounted.
- **The pull request can change only one file,** at a whitelisted path, so the checker, the workflows
  and the data are always `main`'s.
- **`record.yml` has write access.** It runs only on `main`, after a person merged the file, and it
  runs the submission in the same sandbox. No token is passed into the container.
- **Nothing in this repository ever runs a submission outside a sandbox,** except
  `tools/check.py --sandbox local`, which a person runs on their own code.

If you find a way out of the sandbox, a way to make the checker accept something it shouldn't, or a
way to change the ledger without a merge, please report it privately through GitHub's "Report a
vulnerability" (Security tab) and not in a public issue.
