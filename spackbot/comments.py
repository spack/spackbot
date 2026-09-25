# Copyright 2013-2021 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import io
import random
import traceback
import spackbot.helpers as helpers


async def tell_joke(gh):
    """
    Tell a joke to ease the PR tension!
    """
    try:
        joke = await gh.getitem(
            "https://official-joke-api.appspot.com/jokes/programming/random"
        )
    except Exception:
        return "To be honest, I haven't heard any good jokes lately."

    joke = joke[0]
    return f"> {joke['setup']}\n *{joke['punchline']}*\n😄️"


def say_hello():
    """
    Respond to saying hello.
    """
    messages = [
        "Hello!",
        "Hi! How are you?",
        "👋️",
        "Hola!",
        "Hey there!",
        "Howdy!",
        "こんにちは！",
    ]
    return random.choice(messages)


def get_style_message(output):
    """
    Given a terminal output, wrap in a message
    """
    # The output is limited to what GitHub can store in comments, 65,536 4-byte unicode
    # total rounded down -300 for text below
    if len(output) >= 64700:
        output = output[:64682] + "\n... truncated ..."

    return f"""
I was able to run `spack style --fix` for you!
<details>
<summary><b>spack style --fix</b></summary>

```bash
{output}
```
</details>
Keep in mind that I cannot fix your flake8 or mypy errors, so if you have any you'll need to fix them and update the pull request.
If I was able to push to your branch, if you make further changes you will need to pull from your updated branch before pushing again.
"""


def format_error_message(msg, e_type, e_value, tb):
    """
    Given job failure details, format an error message to post.  The
    parameters e_type, e_value, and tb (for traceback) should be the same as
    returned by sys.exc_info().
    """
    buffer = io.StringIO()
    traceback.print_tb(tb, file=buffer)
    tb_contents = buffer.getvalue()
    buffer.close()

    return f"""
{msg}
<details>
<summary><b>Details</b></summary>

```bash
Error: {e_type}, {e_value}
Stack trace:
{tb_contents}
```
</details>
"""


def format_generic_details_msg(msg, details):
    """
    Format a comment to post on a PR.  The message will be printed first,
    followed by a collapsible details message formatted with code style.
    """
    return f"""
{msg}
<details>
<summary><b>Details</b></summary>

```bash
{details}
```
</details>
"""


commands_message = f"""
You can interact with me in many ways!

- `{helpers.botname} hello`: say hello and get a friendly response back!
- `{helpers.botname} help` or `{helpers.botname} commands`: see this message
- `{helpers.botname} run pipeline` or `{helpers.botname} re-run pipeline`: to request a new run of the GitLab CI pipeline
- `{helpers.botname} rebuild everything`: to run a pipeline rebuilding all specs from source.
- `{helpers.botname} fix style` if you have write and would like me to run `spack style --fix` for you.

If you need help or see there might be an issue with me, open an issue [here](https://github.com/spack/spackbot/issues)
"""

unknown_command_message = f"""
Sorry, I don't know that command. Say `{helpers.botname} help` to see what I can do!
"""

style_message = f"""
It looks like you had an issue with style checks! I can help with that if you ask me!  Just say:

`{helpers.botname} fix style`

... and I'll try to fix style and push a commit to your fork with the fix.

Alternatively, you can run:

```bash
$ spack style --fix
```

And then update the pull request here.
"""

cannot_run_pipeline_comment = """\
I'm sorry, gitlab does not have your latest revision yet, I can't run that pipeline for you right now.

One likely possibility is that your PR pipeline has been temporarily [deferred](https://github.com/spack/spack-infrastructure/blob/main/docs/deferred_pipelines.md), in which case, it is awaiting a `develop` pipeline, and will be run when that finishes.

Please check the gitlab commit status message to see if more information is available.
"""
