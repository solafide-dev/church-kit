${privacy}0. **Give its name to the website.** The website's address goes with the name of the repository it is served from.
   Open https://github.com/$church/settings. Under **Repository name** write `$new`, and press **Rename**. Then, in the
   church's folder:

       $remote

   $pushes

   And if `config/github.toml` has a line `repository = "$church"`, change it to `repository = "$ours"`. On every other
   machine with a copy, run the same `git remote` command before anything else: there the old name now leads to the website's
   repository, which anyone can read. The website does not answer from here until step 7.
