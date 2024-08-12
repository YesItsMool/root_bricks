from jinja2 import Environment, FileSystemLoader
import os
import logging

def render_project_templates(details: dict):
    try:
        env = Environment(loader=FileSystemLoader('path/to/templates'))
        context = {
            "project_type": details['type'],
            "frontend": details.get('frontend'),
            "backend": details.get('backend'),
            "database": details.get('database'),
        }

        # Render templates based on the provided context
        render_template(env, 'README.md.j2', context, 'README.md')
        render_template(env, '.gitignore.j2', context, '.gitignore')

        if details.get('frontend') != 'None':
            render_template(env, 'frontend_config.j2', context, 'frontend/config.js')

        if details.get('backend') != 'None':
            render_template(env, 'backend_config.j2', context, 'backend/config.py')

        logging.info("Project templates rendered successfully")
    except Exception as e:
        logging.error(f"Error during template rendering: {str(e)}")
        raise

def render_template(env: Environment, template_name: str, context: dict, output_path: str):
    try:
        template = env.get_template(template_name)
        rendered_content = template.render(context)
        
        with open(output_path, 'w') as f:
            f.write(rendered_content)
        logging.info(f"Rendered template '{template_name}' to '{output_path}'")
    except Exception as e:
        logging.error(f"Error rendering template '{template_name}': {str(e)}")
        raise
