# GitHub Actions test branch CI/CD

This repository now includes a workflow at `.github/workflows/test-semantic-cicd.yml`.

It does three things on every push to `test_branch`:

1. Builds a semantic pre-release version like `1.4.2-test.18`.
2. Builds and pushes the backend and frontend Docker images to the existing ECR repositories from `infra/environments/test/main.tf`.
3. Updates the existing ECS task definitions and deploys both ECS services without running Terraform.

## What you need to create in the GitHub UI

Open GitHub repository settings:

1. Go to `Settings`.
2. Open `Secrets and variables` -> `Actions`.
3. Add the repository secret below:

`AWS_DEPLOY_ROLE_ARN`

Use the IAM role ARN that GitHub Actions should assume through OIDC.

4. Open the `Variables` tab and add these repository variables:

`AWS_REGION=ap-south-1`

`AWS_ECR_BACKEND_REPOSITORY=resume-agent-api`

`AWS_ECR_FRONTEND_REPOSITORY=resume-agent-frontend`

`ECS_BACKEND_CLUSTER=resume-agent-test-backend-ecs-cluster`

`ECS_BACKEND_SERVICE=resume-agent-test-backend-ecs-service`

`ECS_BACKEND_TASK_FAMILY=resume-agent-test-backend-task`

`ECS_FRONTEND_CLUSTER=resume-agent-test-frontend-ecs-cluster`

`ECS_FRONTEND_SERVICE=resume-agent-test-frontend-ecs-service`

`ECS_FRONTEND_TASK_FAMILY=resume-agent-test-frontend-task`

`VITE_API_BASE_URL=`

`VITE_API_TIMEOUT_MS=120000`

`VITE_API_BASE_URL` is intentionally left blank to match the current `infra/deploy-test.sh` and `infra/deploy-test.ps1` behavior.

## What you need to create in the AWS Console

Do this once in the AWS UI:

1. Open `IAM` -> `Identity providers`.
2. If GitHub OIDC is not already configured, create a provider:
   `https://token.actions.githubusercontent.com`
3. Open `IAM` -> `Roles` -> `Create role`.
4. Choose `Web identity`.
5. Select the GitHub OIDC provider.
6. Create a role for this repository's `test_branch`.

Use a trust policy like this:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::688927627267:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:Dailydevloper/Resume-Builder:ref:refs/heads/cicd_branch"
        }
      }
    }
  ]
}
```

Attach a policy that allows:

- ECR login and image push for `resume-agent-api` and `resume-agent-frontend`
- ECS task definition read/register
- ECS service update/describe
- `iam:PassRole` for:
  - `arn:aws:iam::688927627267:role/resume-ecs-task-execution-role`
  - `arn:aws:iam::688927627267:role/resume-app-task-role`

Example inline policy:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ecr:GetAuthorizationToken"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "ecr:BatchCheckLayerAvailability",
        "ecr:CompleteLayerUpload",
        "ecr:DescribeImages",
        "ecr:DescribeRepositories",
        "ecr:InitiateLayerUpload",
        "ecr:PutImage",
        "ecr:UploadLayerPart"
      ],
      "Resource": [
        "arn:aws:ecr:ap-south-1:688927627267:repository/resume-agent-api",
        "arn:aws:ecr:ap-south-1:688927627267:repository/resume-agent-frontend"
      ]
    },
    {
      "Effect": "Allow",
      "Action": [
        "ecs:DescribeTaskDefinition",
        "ecs:RegisterTaskDefinition"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "ecs:DescribeServices",
        "ecs:UpdateService"
      ],
      "Resource": [
        "arn:aws:ecs:ap-south-1:688927627267:service/resume-agent-test-backend-ecs-cluster/resume-agent-test-backend-ecs-service",
        "arn:aws:ecs:ap-south-1:688927627267:service/resume-agent-test-frontend-ecs-cluster/resume-agent-test-frontend-ecs-service"
      ]
    },
    {
      "Effect": "Allow",
      "Action": [
        "iam:PassRole"
      ],
      "Resource": [
        "arn:aws:iam::688927627267:role/resume-ecs-task-execution-role",
        "arn:aws:iam::688927627267:role/resume-app-task-role"
      ]
    }
  ]
}
```

After creating the role, copy its ARN into the GitHub secret `AWS_DEPLOY_ROLE_ARN`.

## How to run it

Automatic:

- Push any commit to `test_branch`.

Manual:

1. Open `Actions` in GitHub.
2. Open `Test Branch Semantic CI/CD`.
3. Click `Run workflow`.

## Notes about the semantic version

The workflow generates image tags from git history using conventional commit style rules:

- `BREAKING CHANGE` or `!` -> major bump
- `feat:` -> minor bump
- everything else -> patch bump

Because this is the test branch, the final Docker tag is a semantic pre-release such as:

`backend-1.4.2-test.18`

and

`frontend-1.4.2-test.18`
