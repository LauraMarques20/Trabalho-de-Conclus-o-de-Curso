from datetime import datetime
import time
from run_query import runQuery
import utils.repository as repository

ISSUE_PR_START = datetime.fromisoformat("2019-11-13T00:00:00+00:00")

def fetchPullRequests():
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
        pullRequests(first: 50, after: $cursor, orderBy: {field: CREATED_AT, direction: ASC}) {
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
            merged
            mergedAt
            author {
              login
            }
            comments(first: 30) {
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

            reviews(first: 30) {
                totalCount

                pageInfo {
                    hasNextPage
                    endCursor
                }

                nodes {
                  id
                  author {
                    login
                  }
                  body
                  bodyText
                  bodyHTML
                  state
                  createdAt
                  comments(first: 10) {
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

        result = data["repository"]["pullRequests"]

        for pr in result["nodes"]:
            createdAt = datetime.fromisoformat(
                pr["createdAt"].replace("Z", "+00:00")
            )

            if createdAt >= ISSUE_PR_START:
              commentData = pr["comments"]
              prComments = commentData["nodes"]
              if commentData["pageInfo"]["hasNextPage"]:
                  prComments.extend(
                      fetchRemainingPullRequestComments(
                          pr["number"],
                          commentData["pageInfo"]["endCursor"]
                      )
                  )
              pr["comments"] = prComments
              reviewsData = pr["reviews"]
              prReviews = reviewsData["nodes"]
              if reviewsData["pageInfo"]["hasNextPage"]:
                  prReviews.extend(
                      fetchRemainingPullRequestReviews(
                          pr["number"],
                          reviewsData["pageInfo"]["endCursor"]
                      )
                  )
              for review in prReviews:
                  reviewCommentData = review["comments"]
                  reviewComment = reviewCommentData["nodes"]
                  if reviewCommentData["pageInfo"]["hasNextPage"]:
                      reviewComment.extend(
                          fetchRemainingPullRequestReviewComments(
                              pr["number"],
                              review["id"],
                              reviewCommentData["pageInfo"]["endCursor"]
                          )
                      )
                  review["comments"] = reviewComment
              pr["reviews"] = prReviews
              yield pr

        if not result["pageInfo"]["hasNextPage"]:
            break

        cursor = result["pageInfo"]["endCursor"]
        time.sleep(0.2)


def fetchRemainingPullRequestComments(pullRequestNumber, cursor):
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
        pullRequest(number: $number) {
          comments(first: 30, after: $cursor) {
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
            "number": pullRequestNumber,
            "cursor": cursor,
        }

        data = runQuery(query, variables)

        result = (data["repository"]["pullRequest"]["comments"])

        comments.extend(result["nodes"])

        print(f"Comentários extras: "f"+{len(result['nodes'])}")

        if not result["pageInfo"]["hasNextPage"]:
            break

        cursor = (
            result["pageInfo"]
            ["endCursor"]
        )

        time.sleep(0.5)

    return comments


def fetchRemainingPullRequestReviews(pullRequestNumber, cursor):
    reviews = []

    query = """
    query($owner: String!, $repo: String!, $number: Int!, $cursor: String) {
      rateLimit {
        limit
        cost
        remaining
        resetAt
      }
      repository(owner: $owner,name: $repo) {
        pullRequest(number: $number) {
          reviews(first: 30, after: $cursor) {
            totalCount
            pageInfo {
              hasNextPage
              endCursor
            }
              nodes {
                id
                author {
                  login
                }
                body
                bodyText
                bodyHTML
                createdAt
                updatedAt
                comments(first: 10) {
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
    }
    """

    while True:

        variables = {
            "owner": repository.OWNER,
            "repo": repository.REPO,
            "number": pullRequestNumber,
            "cursor": cursor,
        }

        data = runQuery(query, variables)

        result = (data["repository"]["pullRequest"]["reviews"])

        reviews.extend(result["nodes"])

        print(f"Análises extras: "f"+{len(result['nodes'])}")

        if not result["pageInfo"]["hasNextPage"]:
            break

        cursor = (result["pageInfo"]["endCursor"])

        time.sleep(0.5)

    return reviews

def fetchRemainingPullRequestReviewComments(pullRequestNumber, reviewId, cursor):
    comments = []

    query = """
    query($reviewId: ID!, $cursor: String) {
      rateLimit {
        limit
        cost
        remaining
        resetAt
      }
      node(id: $reviewId) {
        ... on PullRequestReview {
          comments(first: 10, after: $cursor) {
            pageInfo {
              hasNextPage
              endCursor
            }
            nodes {
              body
              createdAt
            }
          }
        }
      }
    }
    """

    while True:

        variables = {
            "reviewId": reviewId,
            "cursor": cursor,
        }

        data = runQuery(query, variables)

        result = (data["node"]["comments"])

        comments.extend(result["nodes"])

        print(f"Comentários extras da análise {reviewId}: "f"+{len(result['nodes'])}")

        if not result["pageInfo"]["hasNextPage"]:
            break

        cursor = (result["pageInfo"]["endCursor"])

        time.sleep(0.5)

    return comments
