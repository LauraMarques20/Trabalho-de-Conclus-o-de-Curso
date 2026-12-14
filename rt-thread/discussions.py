from datetime import datetime
import time
from run_query import runQuery
import utils.repository as repository

DISCUSSION_START = datetime.fromisoformat("2020-12-01T00:00:00+00:00")

def fetchDiscussions():
    cursor = None

    query = """
    query($owner: String!,$repo: String!,$cursor: String) {
      rateLimit {
        limit
        cost
        remaining
        resetAt
      }
      repository(owner: $owner, name: $repo) {
        discussions(first: 25,after: $cursor,orderBy: {field: CREATED_AT,direction: ASC}) {
          pageInfo {
            hasNextPage
            endCursor
          }
          nodes {
            number
            title
            body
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
                id
                body
                createdAt
                updatedAt
                author {
                  login
                }
                replies(
                  first: 100
                ) {
                  totalCount
                  pageInfo {
                    hasNextPage
                    endCursor
                  }
                  nodes {
                    id
                    body
                    createdAt
                    updatedAt
                    author {
                      login
                    }
                  }
                }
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

        result = (data["repository"]["discussions"])

        for discussion in result["nodes"]:
          createdAt = datetime.fromisoformat(
              discussion["createdAt"].replace("Z", "+00:00")
          )

          if createdAt >= DISCUSSION_START:
            commentsData = discussion["comments"]
            discussionComments = commentsData["nodes"]
            if commentsData["pageInfo"]["hasNextPage"]:
                discussionComments.extend(
                    fetchRemainingDiscussionComments(
                        discussion["number"],
                        commentsData["pageInfo"]["endCursor"]
                    )
                )
            for comment in discussionComments:
                repliesData = comment["replies"]
                commentReplies = repliesData["nodes"]
                if repliesData["pageInfo"]["hasNextPage"]:
                    commentReplies.extend(
                        fetchRemainingReplies(
                            comment["id"],
                            repliesData["pageInfo"]["endCursor"]
                        )
                    )
                comment["replies"] = commentReplies
            discussion["comments"] = discussionComments
            yield discussion

        if not result["pageInfo"]["hasNextPage"]:
            break

        cursor = (result["pageInfo"]["endCursor"])
        time.sleep(0.5)

def fetchRemainingDiscussionComments(discussionNumber, cursor):
    comments = []

    query = """
    query($owner: String!, $repo: String!, $number: Int!, $cursor: String) {
      rateLimit {
        limit
        cost
        remaining
        resetAt
      }
      repository(owner: $owner, name: $repo) {
        discussion(number: $number) {
          comments(first: 100, after: $cursor) {
            pageInfo {
              hasNextPage
              endCursor
            }
            nodes {
              id
              body
              createdAt
              updatedAt
              author {
                login
              }
              replies(
                first: 100
              ) {
                totalCount
                pageInfo {
                  hasNextPage
                  endCursor
                }
                nodes {
                  id
                  body
                  createdAt
                  updatedAt
                  author {
                    login
                  }
                }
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
            "number": discussionNumber,
            "cursor": cursor,
        }

        data = runQuery(query, variables)

        result = (data["repository"]["discussion"]["comments"])

        comments.extend(result["nodes"])

        if not result["pageInfo"]["hasNextPage"]:
            break

        cursor = (result["pageInfo"]["endCursor"])

        time.sleep(0.5)

    return comments

def fetchRemainingReplies(commentId, cursor):
    replies = []

    query = """
    query($commentId: ID!,$cursor: String) {
      rateLimit {
        limit
        cost
        remaining
        resetAt
      }
      node(id: $commentId) {
        ... on DiscussionComment {
          replies(
            first: 100,
            after: $cursor
          ) {
            pageInfo {
              hasNextPage
              endCursor
            }
            nodes {
              id
              body
              createdAt
              updatedAt
              author {
                login
              }
            }
          }
        }
      }
    }
    """

    while True:

        variables = {
            "commentId": commentId,
            "cursor": cursor,
        }

        data = runQuery(query, variables)

        result = (data["node"]["replies"])

        replies.extend(result["nodes"])

        if not result["pageInfo"]["hasNextPage"]:
            break

        cursor = (result["pageInfo"]["endCursor"])

        time.sleep(0.5)

    return replies