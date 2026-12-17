
module "vpc" {
  source = "../../modules/vpc"

  project_name          = var.project_name
  environment           = var.environment
  vpc_cidr              = var.vpc_cidr
  availability_zones    = var.availability_zones
  public_subnet_cidrs   = var.public_subnet_cidrs
  private_subnet_cidrs  = var.private_subnet_cidrs
  database_subnet_cidrs = var.database_subnet_cidrs
  enable_nat_gateway    = var.enable_nat_gateway
}

module "ecr" {
  source = "../../modules/ecr"

  project_name          = var.project_name
  environment           = var.environment
  repository_names      = var.ecr_repository_names
  image_retention_count = var.ecr_image_retention_count
}

module "eks" {
  source = "../../modules/eks"

  cluster_name       = "${var.project_name}-${var.environment}-eks"
  cluster_version    = var.eks_version
  private_subnet_ids = module.vpc.private_subnet_ids
  admin_cidr         = var.eks_admin_cidr

  depends_on = [module.vpc]
}

module "rds" {
  source = "../../modules/rds"

  name                  = "${var.project_name}-${var.environment}-db"
  vpc_id                = module.vpc.vpc_id
  database_subnet_ids   = module.vpc.database_subnet_ids
  eks_security_group_id = module.eks.cluster_security_group_id
  instance_class        = var.rds_instance_class
}
