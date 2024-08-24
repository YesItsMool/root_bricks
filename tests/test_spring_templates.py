# tests/test_spring_templates.py

import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from unittest.mock import patch, mock_open
import os

class TestSpringTemplates(unittest.TestCase):

    def setUp(self):
        template_dir = os.path.abspath('src/root_bricks/templates/backend/spring')
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def test_render_pom_xml_template(self):
        try:
            template = self.env.get_template('pom.xml.j2')
        except TemplateNotFound:
            self.fail("Template 'pom.xml.j2' not found in the expected directory.")

        context = {
            'group_id': 'com.example',
            'artifact_id': 'demo',
            'version': '0.0.1-SNAPSHOT',
            'project_name': 'Demo Project',
            'project_description': 'This is a demo Spring Boot project.'
        }
        rendered_content = template.render(context)

        # Assertions to check that the pom.xml was generated correctly
        self.assertIn('<groupId>com.example</groupId>', rendered_content)
        self.assertIn('<artifactId>demo</artifactId>', rendered_content)
        self.assertIn('<version>0.0.1-SNAPSHOT</version>', rendered_content)
        self.assertIn('<name>Demo Project</name>', rendered_content)

    def test_render_application_properties_template(self):
        try:
            template = self.env.get_template('application.properties.j2')
        except TemplateNotFound:
            self.fail("Template 'application.properties.j2' not found in the expected directory.")

        context = {
            'server_port': 8080,
            'db_host': 'localhost',
            'db_port': 5432,
            'db_name': 'mydatabase',
            'db_user': 'postgres',
            'db_password': 'password',
            'security_user': 'admin',
            'security_password': 'adminpass'
        }
        rendered_content = template.render(context)

        # Assertions to check that application.properties was generated correctly
        self.assertIn('server.port=8080', rendered_content)
        self.assertIn('spring.datasource.url=jdbc:postgresql://localhost:5432/mydatabase', rendered_content)
        self.assertIn('spring.security.user.name=admin', rendered_content)

    def test_render_main_application_template(self):
        try:
            template = self.env.get_template('MainApplication.java.j2')
        except TemplateNotFound:
            self.fail("Template 'MainApplication.java.j2' not found in the expected directory.")

        context = {
            'package_name': 'com.example.demo',
            'class_name': 'DemoApplication'
        }
        rendered_content = template.render(context)

        # Assertions to check that the main application class was generated correctly
        self.assertIn('package com.example.demo;', rendered_content)
        self.assertIn('public class DemoApplication {', rendered_content)
        self.assertIn('SpringApplication.run(DemoApplication.class, args);', rendered_content)

    def test_render_controller_template(self):
        try:
            template = self.env.get_template('Controller.java.j2')
        except TemplateNotFound:
            self.fail("Template 'Controller.java.j2' not found in the expected directory.")

        context = {
            'package_name': 'com.example.demo',
            'controller_name': 'DemoController'
        }
        rendered_content = template.render(context)

        # Assertions to check that the controller class was generated correctly
        self.assertIn('package com.example.demo.controller;', rendered_content)
        self.assertIn('public class DemoController {', rendered_content)
        self.assertIn('@RequestMapping("/api")', rendered_content)

    @patch('builtins.open', new_callable=mock_open)
    def test_template_file_creation(self, mock_file):
        templates = [
            ('pom.xml.j2', 'pom.xml'),
            ('application.properties.j2', 'application.properties'),
            ('MainApplication.java.j2', 'DemoApplication.java'),
            ('Controller.java.j2', 'DemoController.java'),
        ]

        context = {
            'pom.xml.j2': {
                'group_id': 'com.example',
                'artifact_id': 'demo',
                'version': '0.0.1-SNAPSHOT',
                'project_name': 'Demo Project',
                'project_description': 'This is a demo Spring Boot project.'
            },
            'application.properties.j2': {
                'server_port': 8080,
                'db_host': 'localhost',
                'db_port': 5432,
                'db_name': 'mydatabase',
                'db_user': 'postgres',
                'db_password': 'password',
                'security_user': 'admin',
                'security_password': 'adminpass'
            },
            'MainApplication.java.j2': {
                'package_name': 'com.example.demo',
                'class_name': 'DemoApplication'
            },
            'Controller.java.j2': {
                'package_name': 'com.example.demo',
                'controller_name': 'DemoController'
            }
        }

        for template_name, output_file in templates:
            try:
                template = self.env.get_template(template_name)
            except TemplateNotFound:
                self.fail(f"Template '{template_name}' not found in the expected directory.")

            rendered_content = template.render(context[template_name])

            with patch('builtins.open', mock_open()) as mock_file:
                with open(output_file, 'w') as f:
                    f.write(rendered_content)

                mock_file.assert_called_once_with(output_file, 'w')
                mock_file().write.assert_called_once_with(rendered_content)

if __name__ == '__main__':
    unittest.main()
