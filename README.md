# Spackbot

![docs/assets/img/spackbot.png](docs/assets/img/spackbot.png)

This is a GitHub bot for the [Spack](https://github.com/spack/spack)
project. It automates various workflow tasks and handles jobs like:

* Checking and fixing style on pull requests;
* Running and re-running GitLab CI pipelines; and
* Cleaning up GitLab branches and mirrors when pull requests are closed.

Labeling pull requests and requesting reviews from package maintainers are
handled by the `triage` GitHub Actions workflow in
[spack-packages](https://github.com/spack/spack-packages), not by spackbot.

This list could easily expand in the future.

This app was built using [aiohttp](https://github.com/aio-libs/aiohttp) and
[gidgethub](https://github.com/brettcannon/gidgethub), based on @Mariatta's
excellent
[GitHub Bot Tutorial](https://github-bot-tutorial.readthedocs.io/en/latest/).

Want to learn more? Read the

⭐️ [Spackbot Documentation](https://spack.github.io/spackbot) ⭐️

## License

Spack is distributed under the terms of both the MIT license and the
Apache License (Version 2.0). Users may choose either license, at their
option.

All new contributions must be made under both the MIT and Apache-2.0
licenses.

See [LICENSE-MIT](https://github.com/spack/spackbot/blob/master/LICENSE-MIT),
[LICENSE-APACHE](https://github.com/spack/spackbot/blob/master/LICENSE-APACHE),
[COPYRIGHT](https://github.com/spack/spackbot/blob/master/COPYRIGHT), and
[NOTICE](https://github.com/spack/spackbot/blob/master/NOTICE) for details.

SPDX-License-Identifier: (Apache-2.0 OR MIT)

LLNL-CODE-811652
