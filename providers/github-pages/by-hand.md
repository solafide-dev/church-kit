# The website in a repository of its own, by hand

$address

For a person signed in to GitHub as an owner of `$owner`. Do them in this order. Each step can be done again.

$rename
1. **A public repository.** Open https://github.com/organizations/$owner/repositories/new (or
   https://github.com/new for a person's own account). Name: `$name`. Choose **Public**. Add nothing
   to it. **Create repository**. Only the website's finished pages go in it, and anyone can read them.
2. **Let repositories have keys.** Open https://github.com/organizations/$owner/settings/deploy_keys
   and, if they are turned off, turn them on. GitHub turns them off in new organisations.
3. **A key.** On a computer with `ssh-keygen`, in the church's folder:

       ssh-keygen -t ed25519 -N "" -C church-kit -f work/website-key

   - Open https://github.com/$website/settings/keys/new. Title: `$title`. Key: what is in
     `work/website-key.pub`. Tick **Allow write access**. **Add key**.
   - Open https://github.com/$church/settings/secrets/actions/new. Name: `$secret`. Secret: all of
     `work/website-key`, its first and last lines too. **Add secret**.
   - Delete both files. The key is never put in the repository, in a message or in a chat.
4. **Make the church's own repository private,** if it is not. Its settings and data are saved in the next step, and
   anyone could read them. From here until step 7 the website does not answer: a quarter of an hour, when the steps are
   done one after another.
   - The church's own address: $host. If there is one, open https://github.com/$church/settings/pages first and
     **Remove** it there.
   - Open https://github.com/$church/settings. At the bottom, under **Danger Zone**: **Leave fork network**, if it is
     there; then **Change visibility**, **Change to private**.
5. **The settings.** In `config/github-pages.toml`: `repository = "$website"`. In
   `config/make-website.toml`: `url = "$url"`. Then:

       uv run kit save "The website has a repository of its own"

6. **The first website.** Open https://github.com/$church/actions, choose **Make the website and send
   it**, and wait for the run to finish. If none has begun, press **Run workflow**. The pages are then in
   https://github.com/$website.
7. **Serve it.** Open https://github.com/$website/settings/pages. Under **Build and deployment**, choose
   **Deploy from a branch**, the branch **$branch**, the folder **/ (root)**, and **Save**.
8. **The church's own address,** if there is one ($host):
   - On the same page write it under **Custom domain**, and **Save**.
   - If the address is new, whoever manages the church's domain adds one record: that name, `CNAME`,
     `$github`.
   - When GitHub has its certificate (up to an hour), tick **Enforce HTTPS**.
9. **Look.** Open $url and a sermon on it.
