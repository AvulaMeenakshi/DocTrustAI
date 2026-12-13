# Deployment Runbook

## Deployment windows

Production deployments are allowed Tuesday to Thursday between 10:00 and 16:00 UTC.

A change freeze runs from December 15 to January 3.

## Canary releases

Each release goes to a 10 percent canary for 30 minutes before full rollout.

## Rollback

A rollback is triggered when the error rate exceeds 2 percent for 5 minutes.
