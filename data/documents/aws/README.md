# AWS cost optimization

## Right-size compute

Review EC2 instance utilization weekly. Downsize instances that stay under 40% CPU and memory for two weeks. Prefer newer generations (for example Graviton) when the workload is compatible; they often cost less for the same performance.

Stop non-production instances outside business hours. A schedule that runs 10 hours a day, 5 days a week, cuts that instance's compute bill by about 70% versus running 24/7.

## Commit to steady usage

Use Savings Plans or Reserved Instances only for baseline load you are confident will run for 1 or 3 years. Keep burst and unpredictable capacity on On-Demand or Spot.

Spot works well for fault-tolerant jobs: batch processing, CI workers, and stateless containers that can be interrupted.

## Storage and data transfer

Move S3 objects you rarely read to S3 Intelligent-Tiering or Glacier. Delete incomplete multipart uploads and old snapshots you no longer need.

Prefer VPC endpoints for S3 and DynamoDB so traffic stays on the AWS network and avoids NAT gateway data-processing charges.

## Watch the bill

Turn on Cost Explorer and a monthly budget with an alert at 80% of the forecast. Tag resources with `environment` and `owner` so unused spend is easy to find.

Check the top three services in Cost Explorer before changing architecture. Most unexpected bills come from data transfer, idle NAT gateways, or unattached EBS volumes.