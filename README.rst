===========
root_bricks
===========


.. image:: https://img.shields.io/pypi/v/root_bricks.svg
        :target: https://pypi.python.org/pypi/root_bricks

.. image:: https://img.shields.io/travis/YesItsMool/root_bricks.svg
        :target: https://travis-ci.com/YesItsMool/root_bricks

.. image:: https://readthedocs.org/projects/root-bricks/badge/?version=latest
        :target: https://root-bricks.readthedocs.io/en/latest/?version=latest
        :alt: Documentation Status




A package to initialise project directory with custom error handling logging and database integration all in one place


* Free software: GNU General Public License v3
* Documentation: https://root-bricks.readthedocs.io.


Features
--------

* TODO


Command line interface
----------------------

After installing ``root_bricks`` you will have access to the ``root-bricks``
command.

Run the interactive wizard::

    root-bricks interactive

Or provide all options on the command line::


    root-bricks run --project_name MyApp --frontend React \
        --backend Django --database PostgreSQL --environment production

Database requirements
---------------------

Ensure the chosen database engine (PostgreSQL, MySQL, SQLite or MongoDB) is
installed and accessible in your ``PATH``. If ``root_bricks`` cannot locate the
command line tools for a database it will exit with a clear error message.
For example on Debian/Ubuntu you can install PostgreSQL with::

    sudo apt-get install postgresql

Refer to each database's official documentation for platform specific
installation instructions.

Credits
-------

This package was created with Cookiecutter_ and the `audreyr/cookiecutter-pypackage`_ project template.

.. _Cookiecutter: https://github.com/audreyr/cookiecutter
.. _`audreyr/cookiecutter-pypackage`: https://github.com/audreyr/cookiecutter-pypackage
