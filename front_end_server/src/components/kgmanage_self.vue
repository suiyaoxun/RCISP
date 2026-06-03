<template>
  <!-- 自己编写的知识管理页面 -->
  <div class="kgmanage-root">
    <kgecharts :options="kgoptions1" :width="kgwidth" :height="kgheight" @clickNode="clickNode1" @dblclickNode="clickNode2"></kgecharts>
    <my-map-drawer placement="right">
      <div style="width: 500px; padding: 0px 2px;">
        <my-panel title="Operation" theme="background" icon="el-icon-s-tools">
          <el-input
            placeholder="请输入cypher查询语句"
            prefix-icon="el-icon-search"
            v-model="input_cypher"
            clearable>
            <i slot="suffix" class="el-input__icon el-icon-caret-right" @click="cypherSearch"></i>
          </el-input>
          <div class="demo-button" style="padding: 10px 10px;">
            <el-row>
                <el-col :span="4"><div style="font-weight: 900; font-size: 20px; margin-top: 5px; color: black;">视图：</div></el-col>
                <el-col :span="20">
                  <div>
                    <el-button type="primary" size="medium" round @click="clearView">清空视图</el-button>
                    <el-button type="primary" size="medium" round @click="reload">刷新</el-button>
                    <el-button type="danger" size="medium" round @click="matchNodeEdge">联合查询</el-button>
                    <my-dialog
                     :visible.sync="visible_edgenode_match"
                      target="body" 
                      title="联合查询" 
                      width="600px" height="500px" 
                      icon="el-icon-s-tools"
                      submitText="查询"
                      :modal="true"
                      @submit="matchEdgeNodeSubmit('ruleForm0')"
                      @close="dialogClose"
                      @cancel="dialogClose">
                      <el-form :label-position="labelPosition" label-width="120px" :model="formLabelAlign" :rules="rules" ref="ruleForm0">
                          <el-form-item label="头节点标签">
                            <el-input v-model="formLabelAlign.label" clearable></el-input>
                          </el-form-item>
                          <el-form-item label="条件(Key:Value)">
                            <el-input v-model="formLabelAlign.whereAttribute" clearable></el-input>
                          </el-form-item>
                          <el-form-item label="尾节点标签">
                            <el-input v-model="formLabelAlign.tlabel" clearable></el-input>
                          </el-form-item>
                          <el-form-item label="条件(Key:Value)">
                            <el-input v-model="formLabelAlign.twhereAttribute" clearable></el-input>
                          </el-form-item>
                          <el-form-item label="关系类型">
                            <el-input v-model="formLabelAlign.rtype" clearable></el-input>
                          </el-form-item>
                          <el-form-item label="条件(Key:Value)">
                            <el-input v-model="formLabelAlign.rwhereAttribute" clearable></el-input>
                          </el-form-item>
                      </el-form>
                    </my-dialog>
                  </div>
                </el-col>
            </el-row>
            <hr style="FILTER: alpha(opacity=0,finishopacity=0,style=3)" width="100%" color='grey' SIZE=1>
            <el-row>
              <el-col :span="4"><div style="font-weight: 900; font-size: 20px; margin-top: 5px; color: black;">节点：</div></el-col>
                <el-col :span="20">
                  <div>
                    <el-button type="success" size="medium" round @click="node_add">添加</el-button>
                    <el-button type="success" size="medium" round @click="node_set">修改</el-button>
                    <el-button type="success" size="medium" round @click="node_del">删除</el-button>
                    <el-button type="success" size="medium" round @click="node_match">查询</el-button>
                    <my-dialog
                     :visible.sync="visible_node_add"
                      target="body" 
                      title="添加节点" 
                      width="600px" height="240px" 
                      icon="el-icon-s-tools"
                      submitText="创建"
                      :modal="true"
                      @submit="addNodeSubmit('ruleForm1')"
                      @close="dialogClose"
                      @cancel="dialogClose">
                      <el-form :label-position="labelPosition" label-width="120px" :model="formLabelAlign" :rules="rules" ref="ruleForm1">
                          <el-form-item label="标签" prop="label">
                            <el-input v-model="formLabelAlign.label" clearable></el-input>
                          </el-form-item>
                          <el-form-item label="属性(Key:Value)" prop="attribute">
                            <el-input v-model="formLabelAlign.attribute" clearable></el-input>
                          </el-form-item>
                      </el-form>
                    </my-dialog>
                    <my-dialog
                     :visible.sync="visible_node_set"
                      target="body" 
                      title="修改节点" 
                      width="600px" height="240px" 
                      icon="el-icon-s-tools"
                      submitText="修改"
                      :modal="true"
                      @submit="setNodeSubmit('ruleForm2')"
                      @close="dialogClose"
                      @cancel="dialogClose">
                      <el-form :label-position="labelPosition" label-width="120px" :model="formLabelAlign" :rules="rules" ref="ruleForm2">
                          <el-form-item label="节点id" prop="id">
                            <el-input v-model="formLabelAlign.id" clearable></el-input>
                          </el-form-item>
                          <el-form-item label="属性(Key:Value)" prop="attribute">
                            <el-input v-model="formLabelAlign.attribute" clearable></el-input>
                          </el-form-item>
                      </el-form>
                    </my-dialog>
                    <my-dialog
                     :visible.sync="visible_node_del"
                      target="body" 
                      title="删除节点" 
                      width="400px" height="180px" 
                      icon="el-icon-s-tools"
                      submitText="删除"
                      :modal="true"
                      @submit="delNodeSubmit('ruleForm3')"
                      @close="dialogClose"
                      @cancel="dialogClose">
                      <el-form :label-position="labelPosition" label-width="80px" :model="formLabelAlign" :rules="rules" ref="ruleForm3">
                          <el-form-item label="节点id" prop="id">
                            <el-input v-model="formLabelAlign.id" clearable></el-input>
                          </el-form-item>
                      </el-form>
                    </my-dialog>
                    <my-dialog
                     :visible.sync="visible_node_match"
                      target="body" 
                      title="查询节点" 
                      width="600px" height="240px" 
                      icon="el-icon-s-tools"
                      submitText="查询"
                      :modal="true"
                      @submit="matchNodeSubmit('ruleForm4')"
                      @close="dialogClose"
                      @cancel="dialogClose">
                      <el-form :label-position="labelPosition" label-width="120px" :model="formLabelAlign" :rules="rules" ref="ruleForm4">
                          <el-form-item label="标签" prop="label">
                            <el-input v-model="formLabelAlign.label" clearable></el-input>
                          </el-form-item>
                          <el-form-item label="条件(Key:Value)">
                            <el-input v-model="formLabelAlign.whereAttribute" clearable></el-input>
                          </el-form-item>
                      </el-form>
                    </my-dialog>
                  </div>
                </el-col>
            </el-row>
            <hr style="FILTER: alpha(opacity=0,finishopacity=0,style=3)" width="100%" color='grey' SIZE=1>
            <el-row>
              <el-col :span="4"><div style="font-weight: 900; font-size: 20px; margin-top: 5px; color: black;">关系：</div></el-col>
                <el-col :span="20">
                  <div>
                    <el-button type="warning" size="medium" round @click="edge_add">添加</el-button>
                    <el-button type="warning" size="medium" round @click="edge_set">修改</el-button>
                    <el-button type="warning" size="medium" round @click="edge_del">删除</el-button>
                    <el-button type="warning" size="medium" round @click="edge_match">查询</el-button>
                  </div>
                  <my-dialog
                     :visible.sync="visible_edge_add"
                      target="body" 
                      title="添加关系" 
                      width="600px" height="350px" 
                      icon="el-icon-s-tools"
                      submitText="创建"
                      :modal="true"
                      @submit="addEdgeSubmit('ruleForm5')"
                      @close="dialogClose"
                      @cancel="dialogClose">
                      <el-form :label-position="labelPosition" label-width="120px" :model="formLabelAlign" :rules="rules" ref="ruleForm5">
                          <el-form-item label="头节点id" prop="hid">
                            <el-input v-model="formLabelAlign.hid" clearable></el-input>
                          </el-form-item>
                          <el-form-item label="尾节点id" prop="tid">
                            <el-input v-model="formLabelAlign.tid" clearable></el-input>
                          </el-form-item>
                          <el-form-item label="类型(Type)" prop="rtype">
                            <el-input v-model="formLabelAlign.rtype" clearable></el-input>
                          </el-form-item>
                          <el-form-item label="属性(Key:Value)">
                            <el-input v-model="formLabelAlign.attribute" clearable></el-input>
                          </el-form-item>
                      </el-form>
                    </my-dialog>
                  <my-dialog
                     :visible.sync="visible_edge_set"
                      target="body" 
                      title="修改边" 
                      width="600px" height="240px" 
                      icon="el-icon-s-tools"
                      submitText="修改"
                      :modal="true"
                      @submit="setEdgeSubmit('ruleForm6')"
                      @close="dialogClose"
                      @cancel="dialogClose">
                      <el-form :label-position="labelPosition" label-width="120px" :model="formLabelAlign" :rules="rules" ref="ruleForm6">
                          <el-form-item label="边id" prop="id">
                            <el-input v-model="formLabelAlign.id" clearable></el-input>
                          </el-form-item>
                          <el-form-item label="属性(Key:Value)" prop="attribute">
                            <el-input v-model="formLabelAlign.attribute" clearable></el-input>
                          </el-form-item>
                      </el-form>
                    </my-dialog>
                  <my-dialog
                     :visible.sync="visible_edge_del"
                      target="body" 
                      title="删除边" 
                      width="400px" height="180px" 
                      icon="el-icon-s-tools"
                      submitText="删除"
                      :modal="true"
                      @submit="delEdgeSubmit('ruleForm7')"
                      @close="dialogClose"
                      @cancel="dialogClose">
                      <el-form :label-position="labelPosition" label-width="80px" :model="formLabelAlign" :rules="rules" ref="ruleForm7">
                          <el-form-item label="边id" prop="id">
                            <el-input v-model="formLabelAlign.id" clearable></el-input>
                          </el-form-item>
                      </el-form>
                    </my-dialog>
                    <my-dialog
                     :visible.sync="visible_edge_match"
                      target="body" 
                      title="查询边" 
                      width="600px" height="240px" 
                      icon="el-icon-s-tools"
                      submitText="查询"
                      :modal="true"
                      @submit="matchEdgeSubmit('ruleForm8')"
                      @close="dialogClose"
                      @cancel="dialogClose">
                      <el-form :label-position="labelPosition" label-width="120px" :model="formLabelAlign" :rules="rules" ref="ruleForm8">
                          <el-form-item label="类型(Type)" prop="rtype">
                            <el-input v-model="formLabelAlign.rtype" clearable></el-input>
                          </el-form-item>
                          <el-form-item label="条件(Key:Value)">
                            <el-input v-model="formLabelAlign.whereAttribute" clearable></el-input>
                          </el-form-item>
                      </el-form>
                    </my-dialog>
                </el-col>
            </el-row>
            <hr style="FILTER: alpha(opacity=0,finishopacity=0,style=3)" width="100%" color='grey' SIZE=1>
            <el-row>
              <el-col :span="6"><div style="font-weight: 900; font-size: 20px; margin-top: 5px; color: black;">批处理：</div></el-col>
                <el-col :span="18">
                  <div>
                    <el-button type="danger" size="small" round @click="load_xlsx">XLSX</el-button>
                    <el-button type="danger" size="small" round @click="load_csv">CSV</el-button>
                    <el-button type="danger" size="small" round @click="load_shp">SHP</el-button>
                    <el-button type="danger" size="small" round @click="load_geojson">GEOJSON</el-button>
                  </div>
                  <my-dialog
                     :visible.sync="visible_load_xlsx"
                      target="body" 
                      title="导入表格" 
                      width="800px" height="600px" 
                      icon="el-icon-s-tools"
                      submitText="上传"
                      :modal="true"
                      @submit="load_xlsxSubmit"
                      @close="xlsxDialogClose"
                      @cancel="xlsxDialogClose">
                      <input type="file" id="xlsxfile" ref="uploadxlsx" :accept="fileType" @change="xlsxFileChange">
                      <el-table
                      :data="tableData"
                      style="width: 100%"
                      height="465"
                      v-loading="loading"
                      element-loading-text="拼命加载中"
                      element-loading-spinner="el-icon-loading"
                      element-loading-background="rgba(0, 0, 0, 0.8)">
                      <el-table-column
                        prop="head_node_label"
                        label="头节点标签">
                      </el-table-column>
                      <el-table-column
                        prop="head_node_attritute"
                        label="头节点属性">
                      </el-table-column>
                      <el-table-column
                        prop="r_type"
                        label="关系类型">
                      </el-table-column>
                      <el-table-column
                        prop="r_attritube"
                        label="关系属性">
                      </el-table-column>
                      <el-table-column
                        prop="tail_node_label"
                        label="尾节点标签">
                      </el-table-column>
                      <el-table-column
                        prop="tail_node_attribute"
                        label="尾节点属性">
                      </el-table-column>
                    </el-table>
                  </my-dialog>
                  <my-dialog
                     :visible.sync="visible_load_shp"
                      target="body" 
                      title="导入矢量" 
                      width="800px" height="600px" 
                      icon="el-icon-s-tools"
                      submitText="上传"
                      :modal="true"
                      @submit="load_shpSubmit"
                      @close="shpDialogClose"
                      @cancel="shpDialogClose">
                      <input type="file" ref="uploadshp" :accept="fileType" @change="shpFileChange">
                      <my-map
                      :zoom="1"
                      height="97%"
                      v-loading="loading"
                      element-loading-text="拼命加载中"
                      element-loading-spinner="el-icon-loading"
                      element-loading-background="rgba(0, 0, 0, 0.8)">
                        <my-map-geo :json="geo" :key="key"></my-map-geo>
                      </my-map>
                  </my-dialog>
                </el-col>
            </el-row>
          </div>
        </my-panel>
        <my-panel title="Node Information" theme="background" icon="el-icon-info">
          <my-key-val-list :column="nodecolumn" :data="nodedata" border :columns="1"> </my-key-val-list>
        </my-panel>
        <my-panel title="Relationship Information" theme="background" icon="el-icon-link">
          <my-key-val-list :column="edgecolumn" :data="edgedata" border :columns="1"> </my-key-val-list>
        </my-panel>
      </div>
    </my-map-drawer>
  </div>
</template>

<script>
import kgecharts from './kgecharts.vue'
import {options3} from '../assets/js/utilkg'
import axios from '$ui/utils/axios'
// import china from '$ui/charts/geo/china.json'
axios.defaults.baseURL = 'http://127.0.0.1:5000'

export default {
    components: {
      kgecharts
    },
    data() {
        return {
            kgIdList: new Set(),
            kgEdgeIdSet: new Set(),
            kgoptions1: options3,
            kgwidth: '100%',
            kgheight: '560px',
            nodecolumn: [],
            nodedata: {},
            selectedNodeInfo: null,
            edgecolumn: [],
            edgedata: {},
            input_cypher: null,
            visible_node_add: false,
            visible_node_del: false,
            visible_node_set: false,
            visible_node_match: false,
            visible_edge_add: false,
            visible_edge_del: false,
            visible_edge_set: false,
            visible_edge_match: false,
            visible_edgenode_match: false,
            visible_load_xlsx: false,
            visible_load_shp: false,
            labelPosition: 'right',
            formLabelAlign: {
              label: '',
              attribute: '',
              id: '',
              whereAttribute: '',
              hid: '',
              tid: '',
              rtype: '',
              tlabel: '',
              twhereAttribute: '',
              rwhereAttribute: '',
              key: 1
            },
            rules: {
              label: [{ required: true, message: '请输入节点标签', trigger: 'blur' }],
              attribute: [{required: true, message: 'eg:name:\'Ameracation\',task_id:\'demo\'', trigger: 'blur' }],
              id: [{ required: true, message: '请输入节点id', trigger: 'blur' }],
              hid: [{ required: true, message: '请输入头节点id', trigger: 'blur' }],
              tid: [{ required: true, message: '请输入尾节点id', trigger: 'blur' }],
              rtype: [{ required: true, message: '请输入边的类型', trigger: 'blur' }]
            },
            tableData: [{
              head_node_label: 'headLabel',
              head_node_attritute: 'name:\'头节点属性示例\'',
              r_type: 'relationType',
              r_attritube: 'name:\'relationshipAttribute\'',
              tail_node_label: 'tailLabel',
              tail_node_attribute: 'name:\'尾节点属性示例\''
            }, {
              head_node_label: 'country',
              head_node_attritute: 'name:\'中华人民共和国\'',
              r_type: 'province',
              r_attritube: 'name:\'省\'',
              tail_node_label: 'province',
              tail_node_attribute: 'name:\'湖北省\''
            }],
            dataLoading: false,
            filename: '',
            loading: false,
            fileType: '',
            geo: {},
            key: 1
        };
    },
    methods: {
        syncViewportHeight() {
          this.$nextTick(() => {
            if (!this.$el || !this.$el.getBoundingClientRect) return
            const rect = this.$el.getBoundingClientRect()
            const h = Math.max(560, Math.floor(window.innerHeight - rect.top - 8))
            this.kgheight = h + 'px'
          })
        },
        //新添加方法
        getInitNode() {
    console.log('🚀 [kgmanage_self] 获取初始节点...')
    
    axios.get('/manage/kg/getInitNode')
      .then(res => {
        console.log('✅ [kgmanage_self] 初始节点数据:', res.data)
        
        if (res.data.code === 200) {
            // 接收后端节点并重建 categories/legend，保证 category 索引与 legend 对应
            const nodes = res.data.data || []
            const links = res.data.links || []

            // 计算基于 node.value 的唯一类别列表，并把 node.category 重映射为索引
            const uniqueValues = []
            nodes.forEach(n => {
              const v = n.value || 'Unknown'
              if (uniqueValues.indexOf(v) === -1) uniqueValues.push(v)
            })

            const categories = uniqueValues.map(v => ({ name: v }))

            // 重写节点的 category 字段为 categories 数组索引
            nodes.forEach(n => {
              n.category = uniqueValues.indexOf(n.value || 'Unknown')
            })

            this.kgoptions1.series[0].data = nodes
            this.kgoptions1.series[0].links = links
            this.kgoptions1.series[0].categories = categories
            this.kgoptions1.legend.data = uniqueValues

            console.log(`✅ [kgmanage_self] 加载: ${nodes.length} 节点, ${links.length} 边`) 
        } else {
          this.$message.warning('无法加载初始图谱')
        }
      })
      .catch(err => {
        console.error('❌ [kgmanage_self] 初始化失败:', err)
        this.$message.error('加载失败，请检查后端服务')
      })
      },
        // 获取单个节点
        getOneNode(option, key, value, label) {
            axios.get('/manage/kg/getOneNode', {
            params: {
                label: label,
                key: key,
                value: value
            }
            })
            .then((response) => {
              if (this.kgIdList.has(response.data.data.id) === false) {
                  this.kgIdList.add(response.data.data.id)
                  option.series[0].data.push(response.data.data)
              }
            })
            .catch(function (error) {
                console.log(error);
            })
        },
      // 知识图谱节点展开接口
      kgAddNodes(option, id) {
        axios.get('/guotu/kg/update_from_nodeid', {
        params: {
          id: id
        }
        })
        .then((response) => {
          // for in 遍历的key为索引值
          const newNodes = response.data.data || []
          const newLinks = response.data.links || []

          // 合并并去重新节点
          for (const n of newNodes) {
            if (!this.kgIdList.has(n.id)) {
              this.kgIdList.add(n.id)
              option.series[0].data.push(n)
            }
          }

          // 如果有 categories 需要更新，重新计算 categories
          try {
            const allNodes = option.series[0].data || []
            const uniqueValues = []
            allNodes.forEach(n => {
              const v = n.value || 'Unknown'
              if (uniqueValues.indexOf(v) === -1) uniqueValues.push(v)
            })
            option.series[0].categories = uniqueValues.map(v => ({ name: v }))
            option.legend = option.legend || {}
            option.legend.data = uniqueValues
            // remap category indices
            allNodes.forEach(n => { n.category = uniqueValues.indexOf(n.value || 'Unknown') })
          } catch (e) {
            console.warn('重建 categories 失败', e)
          }

          for (const key2 of newLinks) {
            if (this.kgEdgeIdSet.has(key2.id) === false) {
                this.kgEdgeIdSet.add(key2.id)
                option.series[0].links.push(key2)
            }
          }
        })
        .catch(function (error) {
          console.log(error);
        })
      },
    // 单击查看节点详情
      clickNode1(nodeData) {
        if (nodeData && nodeData.data) {
          const d = nodeData.data
          this.selectedNodeInfo = {
            id: d.id || '',
            type: d.label || 'MinorEvent',
            name: d.properties?.name || d.name || '',
            time: d.properties?.time || '',
            location: d.properties?.location || '',
            commander: d.properties?.commander || '',
            content: d.properties?.content || ''
          }
        }
        if (nodeData.dataType === 'node') {
          axios.get('/manage/kg/getNodeInformation', {
          params: {
            nodeid: nodeData.data.id
          }
          })
          .then((response) => {
            this.nodedata = response.data.data
            this.nodecolumn = response.data.column
          })
          .catch(function (error) {
            console.log(error);
          })
        } else {
          axios.get('/manage/kg/getRelationshipInformation', {
          params: {
            relationshipId: nodeData.data.id,
            relationshipType: nodeData.data.value
          }
          })
          .then((response) => {
            this.edgedata = response.data.data
            this.edgecolumn = response.data.column
          })
          .catch(function (error) {
            console.log(error);
          })
        }
        
      },
    //   双击展开
      clickNode2(nodeData) {
        // console.log(this.kgoptions1)
        this.kgAddNodes(this.kgoptions1, nodeData.data.id)
      },
      // cypher查询
      // match(n:country) where n.name='Amer2' delete n
      cypherSearch() {
        if (!this.input_cypher) {
          this.$message.error('请输入查询语句')
        } else {
          axios.get('/manage/kg/runCypher', {
              params: {
                  cypher: this.input_cypher
              }
              })
              .then((response) => {
                if (response.data.data.msg === 200) {
                  this.visible_node_add = false
                  this.$message({
                    message: '执行成功',
                    type: 'success'
                  })
                } else {
                  this.$message.error('语法错误，执行失败')
                }
              })
              .catch(function (error) {
                  console.log(error);
              })
        }
      },
      clearView() {
        this.kgoptions1.series[0].data = []
        this.kgoptions1.series[0].links = []
        this.kgIdList.clear()
        this.kgEdgeIdSet.clear()
      },
      reload() {
        // 初始化知识图谱
        this.clearView()
        console.log('🔄 [kgmanage_self] 刷新图谱')
  this.getInitNode()
      },
      matchNodeEdge() {
        this.visible_edgenode_match = true
      },
      matchEdgeNodeSubmit(formName) {
        this.$refs[formName].validate((valid) => {
          if (valid) {
            axios.get('/manage/kg/matchEdgeNode', {
              params: {
                  hlabel: this.formLabelAlign.label,
                  hwhereAttribute: this.formLabelAlign.whereAttribute,
                  tlabel: this.formLabelAlign.tlabel,
                  twhereAttribute: this.formLabelAlign.twhereAttribute,
                  type: this.formLabelAlign.rtype,
                  rwhereAttribute: this.formLabelAlign.rwhereAttribute
              }
              })
              .then((response) => {
                this.clearView()
                this.kgoptions1.series[0].data = response.data.data
                this.kgoptions1.series[0].links = response.data.links
                for (const key1 of response.data.data) {
                  if (this.kgIdList.has(key1.id) === false) {
                      this.kgIdList.add(key1.id)
                  }
                }
                for (const key2 of response.data.links) {
                  if (this.kgEdgeIdSet.has(key2.id) === false) {
                      this.kgEdgeIdSet.add(key2.id)
                  }
                }
                this.visible_edgenode_match = false
                this.dialogClose()
                if (response.data.msg === '查询失败') {
                  this.$message.error(response.data.msg)
                } else {
                  this.$message({
                    message: response.data.msg,
                    type: 'success'
                  })
                }
              })
              .catch(function (error) {
                  console.log(error);
              })
          }
        })
      },
      node_add() {
        this.visible_node_add = true
      },
      // name:'Ameracation1',task_id:'demo'
      addNodeSubmit(formName) {
        this.$refs[formName].validate((valid) => {
          if (valid) {
            axios.get('/manage/kg/createNode', {
              params: {
                  label: this.formLabelAlign.label,
                  attribute: this.formLabelAlign.attribute
              }
              })
              .then((response) => {
                if (response.data.data.msg === 200) {
                  this.kgoptions1.series[0].data.push(response.data.data)
                  this.kgIdList.add(response.data.data.id)
                  this.visible_node_add = false
                  this.formLabelAlign = {
                    label: '',
                    attribute: ''
                  }
                  this.$message({
                    message: '创建成功',
                    type: 'success'
                  })
                } else {
                  this.$message.error('创建失败')
                }
              })
              .catch(function (error) {
                  console.log(error);
              })
          }
        })
      },
      node_set() {
        this.visible_node_set = true
      },
      // name:'美国2', year:1111,area:123
      setNodeSubmit(formName) {
        this.$refs[formName].validate((valid) => {
          if (valid) {
            axios.get('/manage/kg/setNode', {
              params: {
                  id: this.formLabelAlign.id,
                  attribute: this.formLabelAlign.attribute
              }
              })
              .then((response) => {
                if (response.data.data.msg === 200) {
                  if (this.kgIdList.has(this.formLabelAlign.id)) {
                    const temp = []
                    for (const key1 of this.kgoptions1.series[0].data) {
                      if(key1.id !== this.formLabelAlign.id) {
                        temp.push(key1)
                      }
                    }
                    this.kgoptions1.series[0].data = temp
                    this.kgoptions1.series[0].data.push(response.data.data)
                    this.clickNode1({
                      dataType: 'node',
                      data: {id: this.formLabelAlign.id}
                    })
                  }
                  this.visible_node_set = false
                  this.formLabelAlign = {
                    label: '',
                    attribute: '',
                    id: ''
                  }
                  this.$message({
                    message: '修改成功',
                    type: 'success'
                  })
                } else {
                  this.$message.error('修改失败')
                }
              })
              .catch(function (error) {
                  console.log(error);
              })
          }
        })
      },
      node_del() {
        this.visible_node_del = true
      },
      delNodeSubmit(formName) {
        this.$refs[formName].validate((valid) => {
          if (valid) {
            axios.get('/manage/kg/delNode', {
              params: {
                  id: this.formLabelAlign.id
              }
              })
              .then((response) => {
                if (response.data.data.msg === 200) {
                  if (this.kgIdList.has(this.formLabelAlign.id)) {
                    this.kgIdList.delete(this.formLabelAlign.id)
                    const temp = []
                    for (const key1 of this.kgoptions1.series[0].data) {
                      if(key1.id !== this.formLabelAlign.id) {
                        temp.push(key1)
                      }
                    }
                    this.kgoptions1.series[0].data = temp
                  }
                  this.visible_node_del = false
                  this.formLabelAlign = {
                    label: '',
                    attribute: '',
                    id: ''
                  }
                  this.$message({
                    message: '删除成功',
                    type: 'success'
                  })
                } else {
                  this.$message.error('删除失败,节点有边或id不正确')
                }
              })
              .catch(function (error) {
                  console.log(error);
              })
          } 
        })
      },
      node_match() {
        this.visible_node_match = true
      },
      // name:'中华人民共和国'
      matchNodeSubmit(formName) {
        this.$refs[formName].validate((valid) => {
          if (valid) {
            axios.get('/manage/kg/matchNode', {
              params: {
                  label: this.formLabelAlign.label,
                  whereAttribute: this.formLabelAlign.whereAttribute
              }
              })
              .then((response) => {
                this.clearView()
                this.kgoptions1.series[0].data = response.data.data
                for (const key1 of response.data.data) {
                  if (this.kgIdList.has(key1.id) === false) {
                      this.kgIdList.add(key1.id)
                  }
                }
                this.visible_node_match = false
                this.formLabelAlign = {
                    label: '',
                    whereAttribute: ''
                  }
                if (response.data.data.msg === '查询失败') {
                  this.$message.error(response.data.msg)
                } else {
                  this.$message({
                    message: response.data.msg,
                    type: 'success'
                  })
                }
              })
              .catch(function (error) {
                  console.log(error);
              })
          }
        })
      },
      edge_add() {
        this.visible_edge_add = true
      },
      addEdgeSubmit(formName) {
        this.$refs[formName].validate((valid) => {
          if (valid) {
            axios.get('/manage/kg/createEdge', {
              params: {
                hid: this.formLabelAlign.hid,
                tid: this.formLabelAlign.tid,
                type: this.formLabelAlign.rtype,
                attribute: this.formLabelAlign.attribute
              }
              })
              .then((response) => {
                if (response.data.data.msg === 200) {
                  this.kgAddNodes(this.kgoptions1, this.formLabelAlign.hid)
                  this.visible_edge_add = false
                  this.dialogClose()
                  this.$message({
                    message: '创建成功',
                    type: 'success'
                  })
                } else {
                  this.$message.error('创建失败')
                }
              })
              .catch(function (error) {
                  console.log(error);
              })
          }
        })
      },
      edge_set() {
        this.visible_edge_set = true
      },
      setEdgeSubmit(formName) {
        this.$refs[formName].validate((valid) => {
          if (valid) {
            axios.get('/manage/kg/setEdge', {
              params: {
                  id: this.formLabelAlign.id,
                  attribute: this.formLabelAlign.attribute
              }
              })
              .then((response) => {
                if (response.data.data.msg === 200) {
                  if (this.kgEdgeIdSet.has(this.formLabelAlign.id)) {
                    const temp = []
                    for (const key1 of this.kgoptions1.series[0].links) {
                      if(key1.id !== this.formLabelAlign.id) {
                        temp.push(key1)
                      }
                    }
                    this.kgoptions1.series[0].links = temp
                    this.kgEdgeIdSet.delete(this.formLabelAlign.id)
                    this.kgAddNodes(this.kgoptions1, response.data.data.id)
                    this.clickNode1({
                      dataType: 'edge',
                      data: {id: this.formLabelAlign.id}
                    })
                  }
                  this.visible_edge_set = false
                  this.dialogClose()
                  this.$message({
                    message: '修改成功',
                    type: 'success'
                  })
                } else {
                  this.$message.error('修改失败')
                }
              })
              .catch(function (error) {
                  console.log(error);
              })
          }
        })
      },
      edge_del() {
        this.visible_edge_del = true
      },
      delEdgeSubmit(formName) {
        this.$refs[formName].validate((valid) => {
          if (valid) {
            axios.get('/manage/kg/delEdge', {
              params: {
                  id: this.formLabelAlign.id
              }
              })
              .then((response) => {
                if (response.data.data.msg === 200) {
                  if (this.kgEdgeIdSet.has(this.formLabelAlign.id)) {
                    this.kgEdgeIdSet.delete(this.formLabelAlign.id)
                    const temp = []
                    for (const key1 of this.kgoptions1.series[0].links) {
                      if(key1.id !== this.formLabelAlign.id) {
                        temp.push(key1)
                      }
                    }
                    this.kgoptions1.series[0].links = temp
                  }
                  this.edgedata = {}
                  this.edgecolumn = []
                  this.visible_edge_del = false
                  this.formLabelAlign = {
                    label: '',
                    attribute: '',
                    id: ''
                  }
                  this.$message({
                    message: '删除成功',
                    type: 'success'
                  })
                } else {
                  this.$message.error('删除失败')
                }
              })
              .catch(function (error) {
                  console.log(error);
              })
          } 
        })
      },
      edge_match() {
        this.visible_edge_match = true
      },
      matchEdgeSubmit(formName) {
        this.$refs[formName].validate((valid) => {
          if (valid) {
            axios.get('/manage/kg/matchEdge', {
              params: {
                  type: this.formLabelAlign.rtype,
                  whereAttribute: this.formLabelAlign.whereAttribute
              }
              })
              .then((response) => {
                this.clearView()
                this.kgoptions1.series[0].data = response.data.data
                this.kgoptions1.series[0].links = response.data.links
                for (const key1 of response.data.data) {
                  if (this.kgIdList.has(key1.id) === false) {
                      this.kgIdList.add(key1.id)
                  }
                }
                for (const key2 of response.data.links) {
                  if (this.kgEdgeIdSet.has(key2.id) === false) {
                      this.kgEdgeIdSet.add(key2.id)
                  }
                }
                this.visible_edge_match = false
                this.dialogClose()
                if (response.data.msg === '查询失败') {
                  this.$message.error(response.data.msg)
                } else {
                  this.$message({
                    message: response.data.msg,
                    type: 'success'
                  })
                }
              })
              .catch(function (error) {
                  console.log(error);
              })
          }
        })
      },
      dialogClose() {
        for(const i in this.formLabelAlign) {
          this.formLabelAlign[i] = ''
        }
      },
      load_xlsx() {
        this.visible_load_xlsx = true
        this.fileType = '.xlsx'
      },
      load_csv() {
        this.visible_load_xlsx = true
        this.fileType = '.csv'
      },
      load_xlsxSubmit() {
        if (this.dataLoading) {
          this.loading = true
          axios.get('/manage/kg/xlsxCreateKg', {
              params: {
              }
              })
              .then((response) => {
                for (const key1 of response.data.data) {
                  if (this.kgIdList.has(key1.id) === false) {
                      this.kgIdList.add(key1.id)
                      this.kgoptions1.series[0].data.push(key1)
                  }
                }
                this.loading = false
                this.$notify({
                  title: '成功',
                  message: '知识图谱录入完成',
                  type: 'success'
                })
                this.visible_load_xlsx = false
                this.xlsxDialogClose()
              })
              .catch(function (error) {
                  console.log(error);
                  this.loading = false
              })
        } else if (this.filename === '') {
          this.$message.error('请选择文件')
        } else {
          this.$message.warning('数据正在读取')
        }
      },
      xlsxDialogClose() {
        this.tableData = [{
              head_node_label: 'headLabel',
              head_node_attritute: 'name:\'头节点属性示例\'',
              r_type: 'relationType',
              r_attritube: 'name:\'relationshipAttribute\'',
              tail_node_label: 'tailLabel',
              tail_node_attribute: 'name:\'尾节点属性示例\''
            }, {
              head_node_label: 'country',
              head_node_attritute: 'name:\'中华人民共和国\'',
              r_type: 'province',
              r_attritube: 'name:\'省\'',
              tail_node_label: 'province',
              tail_node_attribute: 'name:\'湖北省\''
            }]
        this.dataLoading = false
        this.filename = ''
        this.loading = false
      },
      xlsxFileChange() {
        // 存在bug，无法获取文件的绝对路径，现状上传文件必须存在multimodal_data文件夹下
        // 获取上传控件dom
        const fileObj = this.$refs.uploadxlsx.files[0]
        this.filename = fileObj.name
        // console.log(fileObj)
        // let url = null;
        // if (window.createObjcectURL !== undefined) { 
        //     url = window.createOjcectURL(fileObj); 
        // } else if (window.URL !== undefined) { 
        //     url = window.URL.createObjectURL(fileObj); 
        // } else if (window.webkitURL !== undefined) { 
        //     url = window.webkitURL.createObjectURL(fileObj);
        // }
        //   const file = new File([url], fileObj.name, { type: 'xlsx' })
        //   console.log(file)
        this.loading = true
        // 应该把数据读取并发送给后端，而不是传文件名
        axios.get('/manage/kg/xlsxFileLoad', {
              params: {
                  filePath: fileObj.name,
                  fileType: this.fileType
              }
              })
              .then((response) => {
                this.tableData = response.data.data
                this.dataLoading = true
                this.loading = false
                this.$notify({
                  title: '读取成功',
                  message: '载入' + this.tableData.length + '条数据',
                  type: 'success'
                })
              })
              .catch(function (error) {
                  console.log(error);
                  this.loading = false
              })
      },
      load_shp() {
        this.visible_load_shp = true
        this.fileType = '.shp'
      },
      load_geojson() {
        this.visible_load_shp = true
        this.fileType = '.json, .geojson'
      },
      shpFileChange() {
        const fileObj = this.$refs.uploadshp.files[0]
        this.filename = fileObj.name
        this.loading = true
        axios.get('/manage/kg/shpFileLoad', {
              params: {
                  filePath: fileObj.name,
                  fileType: this.fileType
              }
              })
              .then((response) => {
                this.geo = response.data.data
                this.key = -this.key
                console.log(this.geo)
                this.dataLoading = true
                this.loading = false
                this.$notify({
                  title: '读取成功',
                  type: 'success'
                })
              })
              .catch(function (error) {
                  console.log(error);
                  this.loading = false
              })
      },
      load_shpSubmit() {
        if (this.dataLoading) {
          this.loading = true
          axios.get('/manage/kg/shpCreateKg', {
              params: {
              }
              })
              .then((response) => {
                for (const key1 of response.data.data) {
                  if (this.kgIdList.has(key1.id) === false) {
                      this.kgIdList.add(key1.id)
                      this.kgoptions1.series[0].data.push(key1)
                  }
                }
                this.loading = false
                this.$notify({
                  title: '成功',
                  message: '知识图谱录入完成',
                  type: 'success'
                })
                this.visible_load_shp = false
                this.shpDialogClose()
              })
              .catch(function (error) {
                  console.log(error);
                  this.loading = false
              })
        } else if (this.filename === '') {
          this.$message.error('请选择文件')
        } else {
          this.$message.warning('数据正在读取')
        }
      },
      shpDialogClose() {
        this.dataLoading = false
        this.filename = ''
        this.loading = false
        this.geo = {}
      }
    },
    created() {
  console.log('🎬 [kgmanage_self] 组件创建')
  this.getInitNode()
    }, 
    mounted() {
      this.syncViewportHeight()
      window.addEventListener('resize', this.syncViewportHeight)
    },
    beforeDestroy() {
      window.removeEventListener('resize', this.syncViewportHeight)
    }
  }
</script>

<style scoped>
.kgmanage-root {
  position: relative;
  display: flex;
  width: 100%;
  min-height: 560px;
  height: 100%;
  background: #0D1520;
  overflow: hidden;
}

/* ── 字体 ── */
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600;700&display=swap');
 
/* ── 布局根 ── */
.kg-root {
  display: flex;
  width: 100%;
  height: 100vh;
  min-height: 700px;
  background: #0D1520;
  font-family: "Noto Serif SC", "Source Han Serif CN", serif;
  color: #F5ECD0;
  overflow: hidden;
}
 
/* ── 画布区（左侧，占满剩余空间） ── */
.kg-canvas-wrap {
  position: relative;
  flex: 1;
  min-width: 0;
  background: #0D1520;
}
 
/* 图例 */
.kg-legend {
  position: absolute;
  top: 16px;
  left: 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  background: rgba(11,18,30,0.78);
  border: 1px solid rgba(192,57,43,0.22);
  border-radius: 8px;
  padding: 10px 14px;
  backdrop-filter: blur(8px);
}
 
.kg-legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: rgba(245,236,208,0.7);
}
 
.kg-legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex-shrink: 0;
}
.kg-legend-dot.major {
  background: #C0392B;
  box-shadow: 0 0 6px rgba(192,57,43,0.8);
}
.kg-legend-dot.minor {
  background: #1A2744;
  border: 1.5px solid #2E4078;
  box-shadow: 0 0 6px rgba(46,64,120,0.6);
}
 
.kg-legend-icon {
  cursor: pointer;
  color: rgba(245,236,208,0.35);
  font-size: 12px;
  transition: color 0.15s;
}
.kg-legend-icon:hover { color: #F5ECD0; }
 
/* ── 右侧操作抽屉 ── */
.kg-drawer {
  width: 300px;
  flex-shrink: 0;
  height: 100%;
  overflow-y: auto;
  background: #101B2C;
  border-left: 1px solid rgba(192,57,43,0.22);
  display: flex;
  flex-direction: column;
  padding: 0 0 20px;
 
  /* 自定义滚动条 */
  scrollbar-width: thin;
  scrollbar-color: rgba(192,57,43,0.3) transparent;
}
.kg-drawer::-webkit-scrollbar { width: 4px; }
.kg-drawer::-webkit-scrollbar-track { background: transparent; }
.kg-drawer::-webkit-scrollbar-thumb {
  background: rgba(192,57,43,0.3);
  border-radius: 4px;
}
 
/* ── Cypher 搜索栏 ── */
.kg-cypher-bar {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 14px 16px 10px;
  border-bottom: 1px solid rgba(255,255,255,0.05);
}
 
.kg-cypher-icon {
  font-size: 18px;
  color: rgba(232,184,75,0.5);
  flex-shrink: 0;
}
 
.kg-cypher-input {
  flex: 1;
  height: 32px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 6px;
  padding: 0 10px;
  color: #F5ECD0;
  font-family: "Courier New", monospace;
  font-size: 12px;
  outline: none;
  transition: border-color 0.2s;
}
.kg-cypher-input::placeholder { color: rgba(245,236,208,0.3); }
.kg-cypher-input:focus { border-color: rgba(192,57,43,0.5); }
 
.kg-cypher-run {
  width: 32px;
  height: 32px;
  border-radius: 6px;
  background: rgba(192,57,43,0.22);
  border: 1px solid rgba(192,57,43,0.5);
  color: #FFCF7A;
  cursor: pointer;
  font-size: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: background 0.2s;
}
.kg-cypher-run:hover { background: rgba(192,57,43,0.4); }
 
/* ── 操作区块 ── */
.kg-section {
  padding: 14px 16px 10px;
}
 
.kg-section-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
}
 
.kg-section-mark {
  width: 3px;
  height: 16px;
  border-radius: 2px;
  background: rgba(192,57,43,0.8);
  flex-shrink: 0;
}
.kg-section-mark.green { background: rgba(39,174,96,0.8); }
.kg-section-mark.amber { background: rgba(230,166,48,0.8); }
.kg-section-mark.blue  { background: rgba(52,120,200,0.8); }
 
.kg-section-label {
  font-size: 13px;
  font-weight: 600;
  color: rgba(245,236,208,0.85);
  letter-spacing: 0.08em;
}
 
/* 按钮组 */
.kg-btn-group {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
 
.kg-btn {
  height: 30px;
  padding: 0 14px;
  border-radius: 6px;
  font-size: 12px;
  font-family: inherit;
  cursor: pointer;
  transition: all 0.18s;
  letter-spacing: 0.04em;
  border: 1px solid transparent;
}
 
.kg-btn.outline {
  background: rgba(255,255,255,0.05);
  border-color: rgba(255,255,255,0.12);
  color: rgba(245,236,208,0.7);
}
.kg-btn.outline:hover {
  background: rgba(255,255,255,0.1);
  color: #F5ECD0;
}
 
.kg-btn.danger {
  background: rgba(192,57,43,0.18);
  border-color: rgba(192,57,43,0.45);
  color: #FFCF7A;
}
.kg-btn.danger:hover {
  background: rgba(192,57,43,0.32);
  border-color: #E74C3C;
}
 
.kg-btn.green {
  background: rgba(39,174,96,0.15);
  border-color: rgba(39,174,96,0.4);
  color: #6FE0A8;
}
.kg-btn.green:hover {
  background: rgba(39,174,96,0.28);
}
 
.kg-btn.amber {
  background: rgba(230,166,48,0.15);
  border-color: rgba(230,166,48,0.4);
  color: #FFCF7A;
}
.kg-btn.amber:hover {
  background: rgba(230,166,48,0.28);
}
 
/* 批处理网格 */
.kg-batch-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}
 
.kg-batch-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  height: 36px;
  border-radius: 6px;
  background: rgba(52,120,200,0.1);
  border: 1px solid rgba(52,120,200,0.3);
  color: rgba(145,190,240,0.85);
  font-size: 12px;
  font-family: inherit;
  letter-spacing: 0.04em;
  cursor: pointer;
  transition: all 0.18s;
}
.kg-batch-btn:hover {
  background: rgba(52,120,200,0.22);
  border-color: rgba(52,120,200,0.55);
  color: #B8D8F8;
}
 
.kg-batch-icon { font-size: 14px; }
 
/* 分隔线 */
.kg-divider {
  height: 1px;
  background: linear-gradient(90deg,
    transparent 0%, rgba(255,255,255,0.07) 30%,
    rgba(255,255,255,0.07) 70%, transparent 100%);
  margin: 0 16px;
}
 
/* ── 节点信息面板 ── */
.kg-info-panel {
  margin: 14px 16px 0;
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(192,57,43,0.2);
  border-radius: 8px;
  padding: 12px 14px;
}
 
.kg-info-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}
 
.kg-info-badge {
  font-size: 10px;
  padding: 2px 8px;
  border-radius: 100px;
}
.kg-info-badge.major {
  background: rgba(192,57,43,0.18);
  border: 1px solid rgba(192,57,43,0.4);
  color: #FFCF7A;
}
.kg-info-badge.minor {
  background: rgba(46,64,120,0.18);
  border: 1px solid rgba(46,64,120,0.4);
  color: #90B8E0;
}
 
.kg-info-id {
  font-size: 10px;
  color: rgba(245,236,208,0.3);
  font-family: monospace;
}
 
.kg-info-name {
  font-size: 14px;
  font-weight: 600;
  color: #F5ECD0;
  margin: 0 0 10px;
  line-height: 1.4;
  border-bottom: 1px solid rgba(192,57,43,0.15);
  padding-bottom: 8px;
}
 
.kg-info-rows {
  display: flex;
  flex-direction: column;
  gap: 5px;
  margin-bottom: 8px;
}
 
.kg-info-row {
  display: flex;
  gap: 8px;
  font-size: 12px;
}
 
.kg-info-key {
  color: rgba(232,184,75,0.65);
  flex-shrink: 0;
  min-width: 42px;
}
 
.kg-info-val {
  color: rgba(245,236,208,0.78);
  line-height: 1.5;
}
 
.kg-info-content {
  font-size: 11px;
  line-height: 1.9;
  color: rgba(245,236,208,0.5);
  border-top: 1px solid rgba(255,255,255,0.05);
  padding-top: 8px;
  max-height: 180px;
  overflow-y: auto;
}
 
/* ── 空态提示 ── */
.kg-info-empty {
  margin: 20px 16px 0;
  text-align: center;
  color: rgba(245,236,208,0.25);
}
 
.kg-info-empty-icon {
  font-size: 28px;
  margin-bottom: 8px;
  opacity: 0.4;
}
 
.kg-info-empty p {
  font-size: 12px;
  letter-spacing: 0.08em;
  margin: 0;
}
</style>
 
