from IPython.display import display, Markdown, FileLink
import pandas as pd
import json


def display_agent_result(result):
    display(Markdown(
        f"## Editorial assessment — {result['proposal_id']}\n"
        f"**Status:** {result['status'].replace('_', ' ').title()}"
    ))

    #summarise the actual execution trace
    steps = []

    for event in result["events"]:

        if event["event"] != "tool_result":
            continue

        tool = event["tool"]
        output = event["result"]
        status = output.get("status", "unknown")

        if status != "ok":
            summary = output.get("reason", status.replace("_", " "))

        elif tool == "get_proposal":
            proposal = output["proposal"]
            missing = output["missing_fields"]

            summary = (
                f"{proposal['title']} — "
                f"{'Missing: ' + ', '.join(missing) if missing else 'Complete submission'}"
            )

        elif tool == "get_publisher_criteria":
            criteria = output["criteria"]
            summary = (
                f"Loaded {len(criteria['evaluation_criteria'])} "
                "evaluation criteria"
            )

        elif tool == "check_publisher_alignment":

            def label(value):
                return {
                    True: "Match",
                    False: "Mismatch",
                    None: "Unknown"
                }[value]

            summary = (
                f"Genre: {label(output['genre_match'])} | "
                f"Audience: {label(output['audience_match'])} | "
                f"Length: {label(output['word_count_match'])}"
            )

        elif tool == "find_comparable_books":
            summary = (
                f"Searched {output['candidate_count']} books. "
                f"Retrieved {len(output['books'])} matches."
            )

        else:
            summary = status

        steps.append({
            "Step": event["step"],
            "Tool": tool,
            "Result": summary
        })

    display(Markdown("### Execution trace"))

    if steps:
        display(pd.DataFrame(steps).style.hide(axis="index"))
    else:
        display(Markdown("No tools were executed."))

    #show retrieved books without full descriptions
    for event in result["events"]:

        if (
            event["event"] == "tool_result"
            and event["tool"] == "find_comparable_books"
        ):
            output = event["result"]
            books = output.get("books", [])

            if not books:
                continue

            display(Markdown(
                f"### Comparable books — Step {event['step']}"
            ))

            display(Markdown(
                f"**Search query:** {output['query']}"
            ))

            comparison = pd.DataFrame([
                {
                    "Title": book["title"],
                    "ID": book["id"],
                    "Similarity": book["similarity"]
                }
                for book in books
            ])

            display(
                comparison.style
                .hide(axis="index")
                .format({"Similarity": "{:.4f}"})
            )

    #final report
    display(Markdown("### Final editorial report"))
    display(Markdown(result["report"]))

    #execution statistics
    usage = result["usage"]

    display(Markdown(
        "### Execution statistics\n"
        f"- **Model calls:** {usage['model_calls']}\n"
        f"- **Input tokens:** {usage['input_tokens']:,}\n"
        f"- **Output tokens:** {usage['output_tokens']:,}\n"
        f"- **Execution time:** {result['elapsed_seconds']:.2f} seconds"
    ))

    display(FileLink(
        result["log_path"],
        result_html_prefix="Full execution log: "
    ))