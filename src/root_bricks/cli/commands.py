import argparse
import logging
from src.root_bricks.core.project_generator import generate_project

# Setup logging configuration
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    parser = argparse.ArgumentParser(description="Generate a full-stack project.")
    
    parser.add_argument('--project_name', type=str, required=True, help="Name of the project")
    parser.add_argument('--frontend', type=str, choices=['React', 'Angular', 'Vue', 'Base'], default='None', help="Frontend technology")
    parser.add_argument('--backend', type=str, choices=['Django', 'Flask', 'Express', 'Spring', 'PHP'], default='None', help="Backend technology")
    parser.add_argument('--database', type=str, choices=['PostgreSQL', 'MySQL', 'SQLite', 'MongoDB'], default='None', help="Database technology")
    parser.add_argument('--environment', type=str, choices=['development', 'production'], default='development', help="Environment type")

    args = parser.parse_args()
    
    details = {
        'project_name': args.project_name,
        'frontend': args.frontend,
        'backend': args.backend,
        'database': args.database,
        'environment': args.environment
    }
    
    generate_project(details)

if __name__ == "__main__":
    main()
