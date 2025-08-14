from pyasn1.type.namedtype import NamedTypes, NamedType, OptionalNamedType
from pyasn1.type.univ import Sequence, SequenceOf, Integer, Choice, OctetString
from pyasn1.type import tag
from ldap3.utils.asn1 import decoder
from ldap3.protocol.controls import build_control

class ByOffsetType(Sequence):
    tagSet = Sequence.tagSet.tagImplicitly(
        tag.Tag(tag.tagClassContext, tag.tagFormatSimple, 0))
    componentType = NamedTypes(NamedType('offset', Integer()),
                               NamedType('contentCount', Integer())
                               )
        
class TargetType(Choice):
    componentType = NamedTypes(NamedType('byOffset', ByOffsetType()),
                               NamedType('greaterThanOrEqual', OctetString().subtype(
                                   implicitTag=tag.Tag(tag.tagClassContext, tag.tagFormatSimple, 1)))
                                )
    
class VirtualListViewRequestType(Sequence):
    componentType = NamedTypes(NamedType('beforeCount', Integer()),
                               NamedType('afterCount', Integer()),
                               NamedType('target', TargetType()),
                               OptionalNamedType('contextID', OctetString())
                               )

class VlvControl:        
    def __init__(self, before_count=0, after_count=0, offset=0, contentCount=0, criticality=False):
        self.before_count = before_count
        self.after_count = after_count
        self.offset = offset
        self.contentCount = contentCount
        self.criticality = criticality

    def encode(self):
        byte_offset = ByOffsetType()
        byte_offset.setComponentByName('offset', self.offset)
        byte_offset.setComponentByName('contentCount', self.contentCount)

        target_type = TargetType()
        target_type.setComponentByName('byOffset', byte_offset)
        
        control_value = VirtualListViewRequestType()
        control_value.setComponentByName('beforeCount', self.before_count)
        control_value.setComponentByName('afterCount', self.after_count)
        control_value.setComponentByName('target', target_type)

        return build_control('2.16.840.1.113730.3.4.9', self.criticality, control_value)
        
class AttributeType(Sequence):
    componentType = NamedTypes(NamedType('attributeType', OctetString()))

class SortKeyList(SequenceOf):
    componentType = Sequence()

class SortControl:
    def __init__(self, controlValues, criticality=False):
        self.controlValues = controlValues
        self.criticality = criticality

    def encode(self):
        sortList = SortKeyList()

        for val in self.controlValues:
            attr_type = AttributeType()
            attr_type.setComponentByName('attributeType', val)
            sortList.setComponentByPosition(0, attr_type)

        return build_control('1.2.840.113556.1.4.473', self.criticality, sortList)
    
def decode_vlv_response(control_value):
    # VirtualListViewResponse ::= SEQUENCE {
    #     targetPosition    INTEGER (0 .. maxInt),
    #     contentCount      INTEGER (0 .. maxInt),
    #     virtualListViewResult ENUMERATED,
    #     contextID     OCTET STRING OPTIONAL }

    decoded, _ = decoder.decode(control_value)
    target_position = int(decoded[0])
    content_count = int(decoded[1])
    result = int(decoded[2])
    context_id = decoded[3] if len(decoded) > 3 else None

    return {'targetPosition': target_position, 'contentCount': content_count, 'result': result, 'contextID': context_id}