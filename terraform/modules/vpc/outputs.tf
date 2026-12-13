
output "vpc_id" {
  description = "ID of the CloudBank VPC"
  value       = aws_vpc.main.id
}

output "vpc_cidr" {
  description = "CIDR block of the VPC"
  value       = aws_vpc.main.cidr_block
}

output "public_subnet_ids" {
  description = "IDs of public subnets"
  value       = aws_subnet.public[*].id
}

output "private_subnet_ids" {
  description = "IDs of private application subnets"
  value       = aws_subnet.private[*].id
}

output "database_subnet_ids" {
  description = "IDs of private database subnets"
  value       = aws_subnet.database[*].id
}

output "nat_gateway_id" {
  description = "NAT Gateway ID, if enabled"
  value       = try(aws_nat_gateway.main[0].id, null)
}

