"""
 File: ecmb_converter.py
 Copyright (c) 2026 Clemens K. (https://github.com/metacreature)

 MIT License

 Permission is hereby granted, free of charge, to any person obtaining a copy
 of this software and associated documentation files (the "Software"), to deal
 in the Software without restriction, including without limitation the rights
 to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 copies of the Software, and to permit persons to whom the Software is
 furnished to do so, subject to the following conditions:

 The above copyright notice and this permission notice shall be included in all
 copies or substantial portions of the Software.

 THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 SOFTWARE.
"""

import os, re
from PIL import Image
from .ecmb_builder_base import ecmbBuilderBase
from ecmblib import ecmbException
from pprint import pprint

class ecmbTester(ecmbBuilderBase):

    def test(self, volumes: int|list[int]) -> None:

        if not self._book_config.is_initialized:
            self._test_raw(volumes)
        else:
            self._test_init(volumes)


    def _test_raw(self, volumes: int|list[int]) -> None:

        double_aspect_ratio = self._builder_config._default_resize_width / self._builder_config._default_resize_height * 1.5

        (chapter_folders, volume_folders) = self._read_folder_structure()
        
        if volume_folders == None:
            self._test_book(double_aspect_ratio, chapter_folders)

        else:
            if volumes != None:
                volumes = volumes if type(volumes) == list else volumes.split(',')
                volumes = [e.strip() for e in volumes]

            volume_nr = 0
            for volume in volume_folders:
                volume_nr += 1
                if volumes and str(volume_nr) not in volumes:
                    continue
                
                self._test_book(double_aspect_ratio, volume['chapters'], volume_nr)

        print('', flush=True)

    def _test_init(self, volumes: int|list[int]) -> None:

        double_aspect_ratio = self._book_config._resize_width / self._book_config._resize_height * 1.5

        if type(self._book_config.navigation_list) == list:
            raise ecmbException('Pro-books are not supported by the tester!')
        
        if type(self._book_config.chapter_list)  == list:
            self._test_book(double_aspect_ratio, self._book_config.chapter_list, self._book_config.meta_data.get('volume'))

        else:
            if volumes != None:
                volumes = volumes if type(volumes) == list else volumes.split(',')
                volumes = [e.strip() for e in volumes]

            volume_nr = 0
            for volume_dir, chapter_list in self._book_config.volume_list.items():
                volume_nr += 1
                if volumes and str(volume_nr) not in volumes:
                    continue

                self._test_book(double_aspect_ratio, chapter_list, volume_nr)


    def _test_book(self, double_aspect_ratio: float, chapter_list: list, volume_nr: int = None) -> None:

        print('', flush=True)
        if volume_nr:
            print(f'Volume {volume_nr}:', flush=True)

        page = 0
        error = False
        for chapter in chapter_list:
            path = chapter['path'] + chapter['name'] if chapter.get('name') else chapter['path']

            image_list = self._get_image_list(path)
            for image in image_list:
                img_obj = Image.open(image['path'] + image['name'])
                if (img_obj.width / img_obj.height) > double_aspect_ratio: 
                    if page % 2 == 1:
                        error = True
                        print('\033[0;33;40m  -- uneven page: '+image['path'].replace(self._source_dir, '') + image['name'] + '\033[0m', flush=True)
                    page += 2
                else:
                    page += 1
                img_obj.close()

        if page % 2 == 1:
            error = True
            print('\033[0;33;40m  -- uneven page-count!\033[0m', flush=True)

        if not error:
            print('\033[1;32;40m  Looks great! \x1b[0m\n', flush=True)

                 
