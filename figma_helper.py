"""
اسکریپت کمکی برای استخراج اطلاعات از Figma
این اسکریپت می‌تواند به شما کمک کند تا اطلاعات طراحی را استخراج کنید
"""

import requests
import json
from typing import Dict, List, Optional


class FigmaHelper:
    """
    کلاس کمکی برای کار با Figma API
    نیاز به Figma Access Token دارد
    """
    
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.base_url = "https://api.figma.com/v1"
        self.headers = {
            "X-Figma-Token": access_token
        }
    
    def get_file_info(self, file_key: str) -> Dict:
        """
        دریافت اطلاعات فایل Figma
        
        Args:
            file_key: کلید فایل Figma (از URL استخراج می‌شود)
                    مثال: از URL https://www.figma.com/file/7DqL9upsrsEYGs2jdq2qHG/Dashboard
                    file_key = 7DqL9upsrsEYGs2jdq2qHG
        """
        url = f"{self.base_url}/files/{file_key}"
        response = requests.get(url, headers=self.headers)
        return response.json()
    
    def extract_file_key_from_url(self, figma_url: str) -> Optional[str]:
        """
        استخراج file_key از URL Figma
        """
        try:
            # فرمت: https://www.figma.com/file/FILE_KEY/...
            parts = figma_url.split('/file/')
            if len(parts) > 1:
                file_key = parts[1].split('/')[0]
                return file_key
        except:
            pass
        return None
    
    def get_nodes(self, file_key: str, node_ids: List[str]) -> Dict:
        """
        دریافت اطلاعات nodeهای خاص
        """
        node_ids_str = ','.join(node_ids)
        url = f"{self.base_url}/files/{file_key}/nodes?ids={node_ids_str}"
        response = requests.get(url, headers=self.headers)
        return response.json()


def analyze_figma_url(figma_url: str) -> Dict:
    """
    تحلیل URL Figma و استخراج اطلاعات اولیه
    
    مثال استفاده:
        url = "https://www.figma.com/design/7DqL9upsrsEYGs2jdq2qHG/Dashboard?node-id=8-2"
        info = analyze_figma_url(url)
        print(info)
    """
    info = {
        "file_key": None,
        "file_name": None,
        "node_id": None,
        "url_type": None
    }
    
    try:
        # استخراج file_key
        if '/file/' in figma_url:
            parts = figma_url.split('/file/')
            if len(parts) > 1:
                file_key = parts[1].split('/')[0]
                info["file_key"] = file_key
                info["url_type"] = "file"
                
                # استخراج نام فایل
                name_part = parts[1].split('/')[1]
                if '?' in name_part:
                    info["file_name"] = name_part.split('?')[0]
                else:
                    info["file_name"] = name_part
                    
        elif '/design/' in figma_url:
            parts = figma_url.split('/design/')
            if len(parts) > 1:
                file_key = parts[1].split('/')[0]
                info["file_key"] = file_key
                info["url_type"] = "design"
                
                # استخراج نام فایل
                name_part = parts[1].split('/')[1]
                if '?' in name_part:
                    info["file_name"] = name_part.split('?')[0]
                else:
                    info["file_name"] = name_part
        
        # استخراج node-id
        if 'node-id=' in figma_url:
            node_id = figma_url.split('node-id=')[1].split('&')[0]
            info["node_id"] = node_id
            
    except Exception as e:
        print(f"خطا در تحلیل URL: {e}")
    
    return info


if __name__ == "__main__":
    # مثال استفاده
    figma_url = "https://www.figma.com/design/7DqL9upsrsEYGs2jdq2qHG/Dashboard?node-id=8-2&t=H4aye2R5YPOML1sj-1"
    
    print("تحلیل URL Figma:")
    print("=" * 50)
    info = analyze_figma_url(figma_url)
    print(json.dumps(info, indent=2, ensure_ascii=False))
    
    print("\n" + "=" * 50)
    print("برای استفاده از Figma API:")
    print("1. یک Figma Access Token از https://www.figma.com/developers/api#access-tokens دریافت کنید")
    print("2. از کلاس FigmaHelper استفاده کنید:")
    print("   helper = FigmaHelper('YOUR_ACCESS_TOKEN')")
    print(f"   file_info = helper.get_file_info('{info['file_key']}')")


