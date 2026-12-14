from datetime import datetime
import time
from run_query import runQuery
import utils.repository as repository

ISSUE_PR_START = datetime.fromisoformat("2019-11-13T00:00:00+00:00")

def fetchIssues():
    cursor = None

    query = """
    query($owner: String!, $repo: String!, $cursor: String) {
      rateLimit {
        limit
        cost
        remaining
        resetAt
      }
      repository(owner: $owner, name: $repo) {
        issues(first: 50, after: $cursor, orderBy: {field: CREATED_AT, direction: ASC}) {
          pageInfo {
            hasNextPage
            endCursor
          }
          nodes {
            number
            title
            body
            state
            createdAt
            updatedAt
            author {
              login
            }
            comments(first: 100) {
                totalCount

                pageInfo {
                    hasNextPage
                    endCursor
                }
                nodes {
                    author {
                        login
                    }
                    body
                    createdAt
                    updatedAt
                }
            }
          }
        }
      }
    }
    """
    while True:
        variables = {
            "owner": repository.OWNER,
            "repo": repository.REPO,
            "cursor": cursor,
        }

        data = runQuery(query, variables)

        result = data["repository"]["issues"]

        for issue in result["nodes"]:
            createdAt = datetime.fromisoformat(
                issue["createdAt"].replace("Z", "+00:00")
            )

            if createdAt >= ISSUE_PR_START:
              commentData = issue["comments"]
              issueComments = commentData["nodes"]
              if commentData["pageInfo"]["hasNextPage"]:
                  issueComments.extend(
                      fetchRemainingIssueComments(
                          issue["number"],
                          commentData["pageInfo"]["endCursor"]
                      )
                  )
              issue["comments"] = issueComments
              yield issue

        if not result["pageInfo"]["hasNextPage"]:
            break

        cursor = result["pageInfo"]["endCursor"]
        time.sleep(0.5)


def fetchRemainingIssueComments(issueNumber, cursor):
    comments = []

    query = """
    query($owner: String!, $repo: String!, $number: Int!, $cursor: String) {
      rateLimit {
        limit
        cost
        remaining
        resetAt
      }
      repository(owner: $owner,name: $repo) {
        issue(number: $number) {
          comments(first: 100, after: $cursor) {
            totalCount
            pageInfo {
              hasNextPage
              endCursor
            }
              nodes {
                author {
                  login
                }
                body
                createdAt
                updatedAt            
            }
          }
        }
      }
    }
    """

    while True:

        variables = {
            "owner": repository.OWNER,
            "repo": repository.REPO,
            "number": issueNumber,
            "cursor": cursor,
        }

        print(f"Issue #{issueNumber} "f"cursor={cursor}")

        data = runQuery(query, variables)

        result = (data["repository"]["issue"]["comments"])

        comments.extend(result["nodes"])

        print(f"Comentários extras: " f"+{len(result['nodes'])}")

        if not result["pageInfo"]["hasNextPage"]:
            break

        cursor = (result["pageInfo"]["endCursor"])

        time.sleep(0.5)

    return comments