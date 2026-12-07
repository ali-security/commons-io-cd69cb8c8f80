# Licensed to the Apache Software Foundation (ASF) under one or more
# contributor license agreements.  See the NOTICE file distributed with
# this work for additional information regarding copyright ownership.
# The ASF licenses this file to You under the Apache License, Version 2.0
# (the "License"); you may not use this file except in compliance with
# the License.  You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# Print every test surefire skipped, with its reason, from target/surefire-reports.
# A JUnit assumption without a message only reports "assumption is not true";
# for those, quote the assume*(...) call(s) from the test method's source as the reason.
import glob
import os
import re
import xml.etree.ElementTree as ET


def assumption_lines(classname, method):
    path = os.path.join('src', 'test', 'java', *classname.split('.')) + '.java'
    if not os.path.exists(path):
        return []
    lines = open(path, encoding='utf-8', errors='replace').read().splitlines()
    out, inside = [], False
    for line in lines:
        if re.search(r'\bvoid\s+%s\s*\(' % re.escape(method), line):
            inside = True
            continue
        if inside:
            if re.match(r'\s{4}(@|public |private |protected |void )', line):
                break
            # a message-less failure comes from an assume call that carries no message
            if 'assume' in line and not re.search(r',\s*"', line):
                out.append(line.strip())
    return out


total = 0
for report in sorted(glob.glob(os.path.join('target', 'surefire-reports', 'TEST-*.xml'))):
    for tc in ET.parse(report).getroot().iter('testcase'):
        skipped = tc.find('skipped')
        if skipped is None:
            continue
        total += 1
        cls, name = tc.get('classname'), tc.get('name')
        reason = skipped.get('message') or ''
        if not reason or 'assumption is not true' in reason:
            found = assumption_lines(cls, name)
            reason = 'unmet assumption in test source: ' + ' ; '.join(found) if found else (reason or 'no message')
        print('SKIPPED %s.%s -- reason: %s' % (cls, name, reason))
print('Total skipped tests: %d' % total)
