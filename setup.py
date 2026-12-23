from setuptools import setup, find_packages
from typing import List
HYPHEN_E_DOT = "-e ."
def get_requirements(file_path: str) -> List[str]:
    """This function will return the list of requirements"""
    requirements = []
    with open(file_path) as file_obj:
        requirements = file_obj.readlines()
        requirements = [req.replace("\n", "") for req in requirements]

        if HYPHEN_E_DOT in requirements:
            requirements.remove(HYPHEN_E_DOT)

    return requirements


setup(
    name='trustlens',
    version='0.0.1',
    author='shubham sonawane',
    description='claim-level hallucination detection for RAG chatbots',
    packages=find_packages(),
    install_requires=get_requirements('requirements.txt')

)