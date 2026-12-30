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

import re, os
from PIL import Image
from tqdm import tqdm
from.ecmb_builder_enums import *
from .ecmb_builder_base import ecmbBuilderBase
from ecmblib import ecmbUtils


class ecmbConverter(ecmbBuilderBase):

    def convert(self, convert_type: CONVERT_TYPE, quality: int = None) -> None:

        convert_type = ecmbUtils.enum_value(convert_type)
        ecmbUtils.validate_enum(True, 'convert_type', convert_type, CONVERT_TYPE)
        
        if quality == None:
            quality = 95
        else:
            if re.match(r'^[0-9]+$', str(quality)):
                quality = int(quality)
            ecmbUtils.validate_int(True, 'quality', quality, min_value = 0, max_value = 100)

        image_list = []
        image_list_tmp = self._get_image_list(self._source_dir, None)

        for image in image_list_tmp:
            if image.get('extension') == convert_type:
                continue
            image_list.append(image);

        cnt = 0
        message_list = []
        for image in tqdm(image_list, desc='  convert images'):

            new_name = re.sub(r'[.][a-z0-9]+$', '', image['name'], re.IGNORECASE)
            new_name += '.'+ convert_type

            if os.path.isfile(image['path'] + new_name):
                message_list.append(f'\033[1;33;40m  -- WARNING: Can\'t convert "' + image['path'] + image['name'] + '" because "' + new_name + '" allready exists!\033[0m')
                continue
                
            try:
                
                pillow_image = Image.open(image['path'] + image['name']).convert('RGB')
                
                if convert_type == CONVERT_TYPE.JPG.value or convert_type == CONVERT_TYPE.JPEG.value:
                    pillow_image.save(image['path'] + new_name, 'jpeg', quality = quality)
                elif convert_type == CONVERT_TYPE.WEBP.value:
                    pillow_image.save(image['path'] + new_name, 'webp', quality = quality, method=6)
                elif convert_type == CONVERT_TYPE.PNG.value:
                    pillow_image.save(image['path'] + new_name, 'png')
                elif convert_type == CONVERT_TYPE.AVIF.value:
                    pillow_image.save(image['path'] + new_name, 'webp', quality = quality)
                else:
                    raise Exception('invalid extension')

                pillow_image.close()
                os.remove(image['path'] + image['name'])
                
                cnt += 1
            except Exception as e:
                message_list.append('\033[1;31;40m  -- ERROR: Converting "' + image['path'] + image['name'] + '" failed!\033[0m')

        print('', flush=True)
        for msg in message_list:
            print(msg, flush=True)

        if len(message_list):
            print(' ', flush=True)

        print(f'\033[1;32;40m  converted {cnt} images\x1b[0m\n', flush=True)
