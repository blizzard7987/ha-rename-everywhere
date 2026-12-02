var Ce=Object.defineProperty;var Ie=Object.getOwnPropertyDescriptor;var g=(o,t,e,i)=>{for(var s=i>1?void 0:i?Ie(t,e):t,n=o.length-1,r;n>=0;n--)(r=o[n])&&(s=(i?r(t,e,s):r(s))||s);return i&&s&&Ce(t,e,s),s};var H=globalThis,j=H.ShadowRoot&&(H.ShadyCSS===void 0||H.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,F=Symbol(),oe=new WeakMap,T=class{constructor(t,e,i){if(this._$cssResult$=!0,i!==F)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(j&&t===void 0){let i=e!==void 0&&e.length===1;i&&(t=oe.get(e)),t===void 0&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),i&&oe.set(e,t))}return t}toString(){return this.cssText}},ae=o=>new T(typeof o=="string"?o:o+"",void 0,F),K=(o,...t)=>{let e=o.length===1?o[0]:t.reduce((i,s,n)=>i+(r=>{if(r._$cssResult$===!0)return r.cssText;if(typeof r=="number")return r;throw Error("Value passed to 'css' function must be a 'css' function result: "+r+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(s)+o[n+1],o[0]);return new T(e,o,F)},le=(o,t)=>{if(j)o.adoptedStyleSheets=t.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let e of t){let i=document.createElement("style"),s=H.litNonce;s!==void 0&&i.setAttribute("nonce",s),i.textContent=e.cssText,o.appendChild(i)}},W=j?o=>o:o=>o instanceof CSSStyleSheet?(t=>{let e="";for(let i of t.cssRules)e+=i.cssText;return ae(e)})(o):o;var{is:De,defineProperty:Ne,getOwnPropertyDescriptor:Me,getOwnPropertyNames:Re,getOwnPropertySymbols:Ue,getPrototypeOf:Oe}=Object,z=globalThis,de=z.trustedTypes,Pe=de?de.emptyScript:"",He=z.reactiveElementPolyfillSupport,C=(o,t)=>o,I={toAttribute(o,t){switch(t){case Boolean:o=o?Pe:null;break;case Object:case Array:o=o==null?o:JSON.stringify(o)}return o},fromAttribute(o,t){let e=o;switch(t){case Boolean:e=o!==null;break;case Number:e=o===null?null:Number(o);break;case Object:case Array:try{e=JSON.parse(o)}catch{e=null}}return e}},L=(o,t)=>!De(o,t),ce={attribute:!0,type:String,converter:I,reflect:!1,useDefault:!1,hasChanged:L};Symbol.metadata??=Symbol("metadata"),z.litPropertyMetadata??=new WeakMap;var b=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=ce){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let i=Symbol(),s=this.getPropertyDescriptor(t,i,e);s!==void 0&&Ne(this.prototype,t,s)}}static getPropertyDescriptor(t,e,i){let{get:s,set:n}=Me(this.prototype,t)??{get(){return this[e]},set(r){this[e]=r}};return{get:s,set(r){let l=s?.call(this);n?.call(this,r),this.requestUpdate(t,l,i)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??ce}static _$Ei(){if(this.hasOwnProperty(C("elementProperties")))return;let t=Oe(this);t.finalize(),t.l!==void 0&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(C("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(C("properties"))){let e=this.properties,i=[...Re(e),...Ue(e)];for(let s of i)this.createProperty(s,e[s])}let t=this[Symbol.metadata];if(t!==null){let e=litPropertyMetadata.get(t);if(e!==void 0)for(let[i,s]of e)this.elementProperties.set(i,s)}this._$Eh=new Map;for(let[e,i]of this.elementProperties){let s=this._$Eu(e,i);s!==void 0&&this._$Eh.set(s,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t)){let i=new Set(t.flat(1/0).reverse());for(let s of i)e.unshift(W(s))}else t!==void 0&&e.push(W(t));return e}static _$Eu(t,e){let i=e.attribute;return i===!1?void 0:typeof i=="string"?i:typeof t=="string"?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),this.renderRoot!==void 0&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map,e=this.constructor.elementProperties;for(let i of e.keys())this.hasOwnProperty(i)&&(t.set(i,this[i]),delete this[i]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return le(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,i){this._$AK(t,i)}_$ET(t,e){let i=this.constructor.elementProperties.get(t),s=this.constructor._$Eu(t,i);if(s!==void 0&&i.reflect===!0){let n=(i.converter?.toAttribute!==void 0?i.converter:I).toAttribute(e,i.type);this._$Em=t,n==null?this.removeAttribute(s):this.setAttribute(s,n),this._$Em=null}}_$AK(t,e){let i=this.constructor,s=i._$Eh.get(t);if(s!==void 0&&this._$Em!==s){let n=i.getPropertyOptions(s),r=typeof n.converter=="function"?{fromAttribute:n.converter}:n.converter?.fromAttribute!==void 0?n.converter:I;this._$Em=s;let l=r.fromAttribute(e,n.type);this[s]=l??this._$Ej?.get(s)??l,this._$Em=null}}requestUpdate(t,e,i,s=!1,n){if(t!==void 0){let r=this.constructor;if(s===!1&&(n=this[t]),i??=r.getPropertyOptions(t),!((i.hasChanged??L)(n,e)||i.useDefault&&i.reflect&&n===this._$Ej?.get(t)&&!this.hasAttribute(r._$Eu(t,i))))return;this.C(t,e,i)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(t,e,{useDefault:i,reflect:s,wrapped:n},r){i&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,r??e??this[t]),n!==!0||r!==void 0)||(this._$AL.has(t)||(this.hasUpdated||i||(e=void 0),this._$AL.set(t,e)),s===!0&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let t=this.scheduleUpdate();return t!=null&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[s,n]of this._$Ep)this[s]=n;this._$Ep=void 0}let i=this.constructor.elementProperties;if(i.size>0)for(let[s,n]of i){let{wrapped:r}=n,l=this[s];r!==!0||this._$AL.has(s)||l===void 0||this.C(s,void 0,n,l)}}let t=!1,e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(i=>i.hostUpdate?.()),this.update(e)):this._$EM()}catch(i){throw t=!1,this._$EM(),i}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(t){}firstUpdated(t){}};b.elementStyles=[],b.shadowRootOptions={mode:"open"},b[C("elementProperties")]=new Map,b[C("finalized")]=new Map,He?.({ReactiveElement:b}),(z.reactiveElementVersions??=[]).push("2.1.2");var ee=globalThis,pe=o=>o,B=ee.trustedTypes,he=B?B.createPolicy("lit-html",{createHTML:o=>o}):void 0,be="$lit$",y=`lit$${Math.random().toFixed(9).slice(2)}$`,ve="?"+y,je=`<${ve}>`,k=document,N=()=>k.createComment(""),M=o=>o===null||typeof o!="object"&&typeof o!="function",te=Array.isArray,ze=o=>te(o)||typeof o?.[Symbol.iterator]=="function",J=`[ 	
\f\r]`,D=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,ue=/-->/g,_e=/>/g,$=RegExp(`>|${J}(?:([^\\s"'>=/]+)(${J}*=${J}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),ge=/'/g,fe=/"/g,ye=/^(?:script|style|textarea|title)$/i,ie=o=>(t,...e)=>({_$litType$:o,strings:t,values:e}),d=ie(1),nt=ie(2),rt=ie(3),A=Symbol.for("lit-noChange"),p=Symbol.for("lit-nothing"),me=new WeakMap,w=k.createTreeWalker(k,129);function xe(o,t){if(!te(o)||!o.hasOwnProperty("raw"))throw Error("invalid template strings array");return he!==void 0?he.createHTML(t):t}var Le=(o,t)=>{let e=o.length-1,i=[],s,n=t===2?"<svg>":t===3?"<math>":"",r=D;for(let l=0;l<e;l++){let a=o[l],c,h,u=-1,m=0;for(;m<a.length&&(r.lastIndex=m,h=r.exec(a),h!==null);)m=r.lastIndex,r===D?h[1]==="!--"?r=ue:h[1]!==void 0?r=_e:h[2]!==void 0?(ye.test(h[2])&&(s=RegExp("</"+h[2],"g")),r=$):h[3]!==void 0&&(r=$):r===$?h[0]===">"?(r=s??D,u=-1):h[1]===void 0?u=-2:(u=r.lastIndex-h[2].length,c=h[1],r=h[3]===void 0?$:h[3]==='"'?fe:ge):r===fe||r===ge?r=$:r===ue||r===_e?r=D:(r=$,s=void 0);let v=r===$&&o[l+1].startsWith("/>")?" ":"";n+=r===D?a+je:u>=0?(i.push(c),a.slice(0,u)+be+a.slice(u)+y+v):a+y+(u===-2?l:v)}return[xe(o,n+(o[e]||"<?>")+(t===2?"</svg>":t===3?"</math>":"")),i]},R=class o{constructor({strings:t,_$litType$:e},i){let s;this.parts=[];let n=0,r=0,l=t.length-1,a=this.parts,[c,h]=Le(t,e);if(this.el=o.createElement(c,i),w.currentNode=this.el.content,e===2||e===3){let u=this.el.content.firstChild;u.replaceWith(...u.childNodes)}for(;(s=w.nextNode())!==null&&a.length<l;){if(s.nodeType===1){if(s.hasAttributes())for(let u of s.getAttributeNames())if(u.endsWith(be)){let m=h[r++],v=s.getAttribute(u).split(y),P=/([.?@])?(.*)/.exec(m);a.push({type:1,index:n,name:P[2],strings:v,ctor:P[1]==="."?G:P[1]==="?"?Y:P[1]==="@"?X:E}),s.removeAttribute(u)}else u.startsWith(y)&&(a.push({type:6,index:n}),s.removeAttribute(u));if(ye.test(s.tagName)){let u=s.textContent.split(y),m=u.length-1;if(m>0){s.textContent=B?B.emptyScript:"";for(let v=0;v<m;v++)s.append(u[v],N()),w.nextNode(),a.push({type:2,index:++n});s.append(u[m],N())}}}else if(s.nodeType===8)if(s.data===ve)a.push({type:2,index:n});else{let u=-1;for(;(u=s.data.indexOf(y,u+1))!==-1;)a.push({type:7,index:n}),u+=y.length-1}n++}}static createElement(t,e){let i=k.createElement("template");return i.innerHTML=t,i}};function S(o,t,e=o,i){if(t===A)return t;let s=i!==void 0?e._$Co?.[i]:e._$Cl,n=M(t)?void 0:t._$litDirective$;return s?.constructor!==n&&(s?._$AO?.(!1),n===void 0?s=void 0:(s=new n(o),s._$AT(o,e,i)),i!==void 0?(e._$Co??=[])[i]=s:e._$Cl=s),s!==void 0&&(t=S(o,s._$AS(o,t.values),s,i)),t}var Z=class{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:i}=this._$AD,s=(t?.creationScope??k).importNode(e,!0);w.currentNode=s;let n=w.nextNode(),r=0,l=0,a=i[0];for(;a!==void 0;){if(r===a.index){let c;a.type===2?c=new U(n,n.nextSibling,this,t):a.type===1?c=new a.ctor(n,a.name,a.strings,this,t):a.type===6&&(c=new Q(n,this,t)),this._$AV.push(c),a=i[++l]}r!==a?.index&&(n=w.nextNode(),r++)}return w.currentNode=k,s}p(t){let e=0;for(let i of this._$AV)i!==void 0&&(i.strings!==void 0?(i._$AI(t,i,e),e+=i.strings.length-2):i._$AI(t[e])),e++}},U=class o{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,i,s){this.type=2,this._$AH=p,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=i,this.options=s,this._$Cv=s?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return e!==void 0&&t?.nodeType===11&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=S(this,t,e),M(t)?t===p||t==null||t===""?(this._$AH!==p&&this._$AR(),this._$AH=p):t!==this._$AH&&t!==A&&this._(t):t._$litType$!==void 0?this.$(t):t.nodeType!==void 0?this.T(t):ze(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==p&&M(this._$AH)?this._$AA.nextSibling.data=t:this.T(k.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:i}=t,s=typeof i=="number"?this._$AC(t):(i.el===void 0&&(i.el=R.createElement(xe(i.h,i.h[0]),this.options)),i);if(this._$AH?._$AD===s)this._$AH.p(e);else{let n=new Z(s,this),r=n.u(this.options);n.p(e),this.T(r),this._$AH=n}}_$AC(t){let e=me.get(t.strings);return e===void 0&&me.set(t.strings,e=new R(t)),e}k(t){te(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,i,s=0;for(let n of t)s===e.length?e.push(i=new o(this.O(N()),this.O(N()),this,this.options)):i=e[s],i._$AI(n),s++;s<e.length&&(this._$AR(i&&i._$AB.nextSibling,s),e.length=s)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let i=pe(t).nextSibling;pe(t).remove(),t=i}}setConnected(t){this._$AM===void 0&&(this._$Cv=t,this._$AP?.(t))}},E=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,i,s,n){this.type=1,this._$AH=p,this._$AN=void 0,this.element=t,this.name=e,this._$AM=s,this.options=n,i.length>2||i[0]!==""||i[1]!==""?(this._$AH=Array(i.length-1).fill(new String),this.strings=i):this._$AH=p}_$AI(t,e=this,i,s){let n=this.strings,r=!1;if(n===void 0)t=S(this,t,e,0),r=!M(t)||t!==this._$AH&&t!==A,r&&(this._$AH=t);else{let l=t,a,c;for(t=n[0],a=0;a<n.length-1;a++)c=S(this,l[i+a],e,a),c===A&&(c=this._$AH[a]),r||=!M(c)||c!==this._$AH[a],c===p?t=p:t!==p&&(t+=(c??"")+n[a+1]),this._$AH[a]=c}r&&!s&&this.j(t)}j(t){t===p?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}},G=class extends E{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===p?void 0:t}},Y=class extends E{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==p)}},X=class extends E{constructor(t,e,i,s,n){super(t,e,i,s,n),this.type=5}_$AI(t,e=this){if((t=S(this,t,e,0)??p)===A)return;let i=this._$AH,s=t===p&&i!==p||t.capture!==i.capture||t.once!==i.once||t.passive!==i.passive,n=t!==p&&(i===p||s);s&&this.element.removeEventListener(this.name,this,i),n&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}},Q=class{constructor(t,e,i){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=i}get _$AU(){return this._$AM._$AU}_$AI(t){S(this,t)}};var Be=ee.litHtmlPolyfillSupport;Be?.(R,U),(ee.litHtmlVersions??=[]).push("3.3.3");var $e=(o,t,e)=>{let i=e?.renderBefore??t,s=i._$litPart$;if(s===void 0){let n=e?.renderBefore??null;i._$litPart$=s=new U(t.insertBefore(N(),n),n,void 0,e??{})}return s._$AI(o),s};var se=globalThis,x=class extends b{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=$e(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return A}};x._$litElement$=!0,x.finalized=!0,se.litElementHydrateSupport?.({LitElement:x});var qe=se.litElementPolyfillSupport;qe?.({LitElement:x});(se.litElementVersions??=[]).push("4.2.2");var we=o=>(t,e)=>{e!==void 0?e.addInitializer(()=>{customElements.define(o,t)}):customElements.define(o,t)};var Ve={attribute:!0,type:String,converter:I,reflect:!1,hasChanged:L},Fe=(o=Ve,t,e)=>{let{kind:i,metadata:s}=e,n=globalThis.litPropertyMetadata.get(s);if(n===void 0&&globalThis.litPropertyMetadata.set(s,n=new Map),i==="setter"&&((o=Object.create(o)).wrapped=!0),n.set(e.name,o),i==="accessor"){let{name:r}=e;return{set(l){let a=t.get.call(this);t.set.call(this,l),this.requestUpdate(r,a,o,!0,l)},init(l){return l!==void 0&&this.C(r,void 0,o,l),l}}}if(i==="setter"){let{name:r}=e;return function(l){let a=this[r];t.call(this,l),this.requestUpdate(r,a,o,!0,l)}}throw Error("Unsupported decorator location: "+i)};function O(o){return(t,e)=>typeof e=="object"?Fe(o,t,e):((i,s,n)=>{let r=s.hasOwnProperty(n);return s.constructor.createProperty(n,i),r?Object.getOwnPropertyDescriptor(s,n):void 0})(o,t,e)}function f(o){return O({...o,state:!0,attribute:!1})}var ne={title:"Rename Everywhere",step:"Step {n} of 3",step_rename:"Rename",step_preview:"Preview",step_done:"Done",form_heading:"Which entity should get a new ID?",entity:"Entity",entity_placeholder:"Search by name or ID",entity_none:"No entity matches.",entity_change:"Choose another",new_id:"New ID",suggestions:"Suggestions from area and name",keeps_name:"The display name \u201C{name}\u201D stays as it is. History and statistics move along.",search:"Find every place",searching:"Searching\u2026",id_ok:"Valid and not taken yet",id_empty:"Enter the new ID.",id_invalid:"Only lower-case letters, digits and underscores, not at the start or end.",id_same:"This is the current ID.",id_taken:"Another entity already has this ID.",recent:"Recently renamed",recent_none:"Nothing renamed yet.",places_n:"{n} places",place_1:"1 place",undo:"Undo",undo_confirm:"Put everything back?",yes:"Yes",no:"No",undoing:"Putting back\u2026",status_undone:"undone",status_rolled_back:"not carried out",status_in_progress:"interrupted",undo_done:"Everything is back as it was.",undo_force:"Restore the backup anyway",undo_force_hint:"Edits made after the rename will be lost.",preview_heading:"This will change",preview_nothing:"Nothing uses this ID",nothing_text:"No file and no dashboard refers to this entity. You can still rename it: history and statistics move along.",pill_places:"places",pill_sources:"locations",pill_manual_1:"1 place to check by hand",pill_manual_n:"{n} places to check by hand",pill_uncertain:"uncertain, not ticked",dashboard:"Dashboard",dashboard_default:"Overview",line:"Line {n}",where_comment:"comment",where_key:"key",certain:"certain",likely:"likely",uncertain:"uncertain",show_more:"Show {n} more",show_less:"Show fewer",select_all:"All",select_none:"None",manual_heading:"Please check by hand",manual_text:"These places put an ID together while they run. They may mean this entity and cannot be changed automatically.",problems_heading:"This rename is not possible",problem_invalid_old_id:"{id} is not a valid entity ID.",problem_invalid_new_id:"{detail} is not a valid entity ID.",problem_same_id:"The new ID is the current one.",problem_domain_changed:"The part before the dot cannot change ({id} \u2192 {detail}).",problem_duplicate_target:"{detail} is used as a new ID twice.",problem_unknown_entity:"{id} does not exist.",problem_target_exists:"{detail} is already taken.",problem_not_in_registry:"{id} has no unique ID, so Home Assistant cannot rename it. Change it where it is defined.",skipped_files:"Not searched (too large or unreadable): {files}",dashboards_unreadable:"Dashboards could not be read and are not part of this preview.",footer_hint:"Everything is backed up first. Then Home Assistant checks the configuration.",back:"Back",apply_n:"Change {n} places",apply_1:"Change 1 place",apply_0:"Rename the entity",applying:"Changing\u2026",done_n:"{n} places changed",done_1:"1 place changed",done_0:"Entity renamed",ok_backup:"Backup created",ok_changed:"{what} changed",files_1:"1 file",files_n:"{n} files",dashboards_1:"1 dashboard",dashboards_n:"{n} dashboards",and:" and ",ok_config:"Configuration checked, no new errors",ok_renamed:"Entity renamed, history moved along",ok_reload:"Reloaded, no restart needed",bad_reload:"Reloading failed for {list}. Restart Home Assistant to be sure.",ok_verified_none:"Checked again: the old ID is gone",ok_verified_left:"Checked again: the old ID only remains where you left it",bad_verified:"Checked again: {n} places still use the old ID",left_heading_1:"1 place left for you",left_heading_n:"{n} places left for you",left_text:"Places you unticked, and places that build the ID while they run.",undo_text:"Not right after all? Undo puts every place and the old ID back.",another:"Rename another",coffee_text:"Did it save you an evening?",coffee_link:"Buy me a coffee",error_heading:"That did not work"},Ke={title:"Rename Everywhere",step:"Schritt {n} von 3",step_rename:"Umbenennen",step_preview:"Vorschau",step_done:"Fertig",form_heading:"Welche Entit\xE4t soll eine neue ID bekommen?",entity:"Entit\xE4t",entity_placeholder:"Nach Name oder ID suchen",entity_none:"Keine passende Entit\xE4t.",entity_change:"Andere w\xE4hlen",new_id:"Neue ID",suggestions:"Vorschl\xE4ge aus Bereich und Name",keeps_name:"Der Anzeigename \u201E{name}\u201C bleibt, wie er ist. Verlauf und Statistik wandern mit.",search:"Fundstellen suchen",searching:"Suche l\xE4uft\u2026",id_ok:"G\xFCltig und noch nicht vergeben",id_empty:"Bitte die neue ID eingeben.",id_invalid:"Nur Kleinbuchstaben, Ziffern und Unterstriche, nicht am Anfang oder Ende.",id_same:"Das ist die bisherige ID.",id_taken:"Diese ID hat schon eine andere Entit\xE4t.",recent:"Zuletzt umbenannt",recent_none:"Noch nichts umbenannt.",places_n:"{n} Stellen",place_1:"1 Stelle",undo:"R\xFCckg\xE4ngig",undo_confirm:"Alles zur\xFCckstellen?",yes:"Ja",no:"Nein",undoing:"Wird zur\xFCckgestellt\u2026",status_undone:"zur\xFCckgestellt",status_rolled_back:"nicht ausgef\xFChrt",status_in_progress:"abgebrochen",undo_done:"Alles ist wieder wie vorher.",undo_force:"Sicherung trotzdem zur\xFCckspielen",undo_force_hint:"\xC4nderungen nach der Umbenennung gehen dabei verloren.",preview_heading:"Das wird ge\xE4ndert",preview_nothing:"Nichts verwendet diese ID",nothing_text:"Keine Datei und kein Dashboard verweist auf diese Entit\xE4t. Umbenennen geht trotzdem: Verlauf und Statistik wandern mit.",pill_places:"Fundstellen",pill_sources:"Orte",pill_manual_1:"1 Stelle von Hand pr\xFCfen",pill_manual_n:"{n} Stellen von Hand pr\xFCfen",pill_uncertain:"unsicher, nicht angehakt",dashboard:"Dashboard",dashboard_default:"\xDCbersicht",line:"Zeile {n}",where_comment:"Kommentar",where_key:"Schl\xFCssel",certain:"sicher",likely:"wahrscheinlich",uncertain:"unsicher",show_more:"{n} weitere zeigen",show_less:"Weniger zeigen",select_all:"Alle",select_none:"Keine",manual_heading:"Bitte von Hand pr\xFCfen",manual_text:"Diese Stellen setzen eine ID erst beim Ausf\xFChren zusammen. Sie k\xF6nnen diese Entit\xE4t meinen und lassen sich nicht automatisch \xE4ndern.",problems_heading:"Diese Umbenennung ist nicht m\xF6glich",problem_invalid_old_id:"{id} ist keine g\xFCltige Entit\xE4ts-ID.",problem_invalid_new_id:"{detail} ist keine g\xFCltige Entit\xE4ts-ID.",problem_same_id:"Die neue ID ist die bisherige.",problem_domain_changed:"Der Teil vor dem Punkt kann sich nicht \xE4ndern ({id} \u2192 {detail}).",problem_duplicate_target:"{detail} wird zweimal als neue ID verwendet.",problem_unknown_entity:"{id} gibt es nicht.",problem_target_exists:"{detail} ist schon vergeben.",problem_not_in_registry:"{id} hat keine eindeutige ID, deshalb kann Home Assistant sie nicht umbenennen. Bitte dort \xE4ndern, wo sie definiert ist.",skipped_files:"Nicht durchsucht (zu gro\xDF oder nicht lesbar): {files}",dashboards_unreadable:"Die Dashboards lie\xDFen sich nicht lesen und sind nicht Teil dieser Vorschau.",footer_hint:"Vor dem \xC4ndern wird alles gesichert. Danach pr\xFCft Home Assistant die Konfiguration.",back:"Zur\xFCck",apply_n:"{n} Stellen \xE4ndern",apply_1:"1 Stelle \xE4ndern",apply_0:"Entit\xE4t umbenennen",applying:"Wird ge\xE4ndert\u2026",done_n:"{n} Stellen ge\xE4ndert",done_1:"1 Stelle ge\xE4ndert",done_0:"Entit\xE4t umbenannt",ok_backup:"Sicherung angelegt",ok_changed:"{what} ge\xE4ndert",files_1:"1 Datei",files_n:"{n} Dateien",dashboards_1:"1 Dashboard",dashboards_n:"{n} Dashboards",and:" und ",ok_config:"Konfiguration gepr\xFCft, keine neuen Fehler",ok_renamed:"Entit\xE4t umbenannt, Verlauf \xFCbernommen",ok_reload:"Neu geladen, kein Neustart n\xF6tig",bad_reload:"Neu laden ist f\xFCr {list} gescheitert. Bitte Home Assistant neu starten, um sicherzugehen.",ok_verified_none:"Nachgepr\xFCft: die alte ID kommt nicht mehr vor",ok_verified_left:"Nachgepr\xFCft: die alte ID steht nur noch dort, wo du sie gelassen hast",bad_verified:"Nachgepr\xFCft: {n} Stellen verwenden noch die alte ID",left_heading_1:"Noch 1 Stelle von Hand",left_heading_n:"Noch {n} Stellen von Hand",left_text:"Stellen, die du abgew\xE4hlt hast, und Stellen, die die ID erst beim Ausf\xFChren bilden.",undo_text:"Doch nicht richtig? R\xFCckg\xE4ngig stellt jede Stelle und die alte ID wieder her.",another:"Weitere umbenennen",coffee_text:"Hat es dir einen Abend erspart?",coffee_link:"Einen Kaffee spendieren",error_heading:"Das hat nicht geklappt"},We={en:ne,de:Ke};function ke(o){let t=We[(o??"en").split("-")[0]]??ne;return(e,i={})=>(t[e]??ne[e]).replace(/\{(\w+)\}/g,(s,n)=>String(i[n]??""))}var Ae=K`
  :host {
    --re-bg: var(--primary-background-color, #f3f5f8);
    --re-card: var(--card-background-color, #ffffff);
    --re-line: var(--divider-color, #dce1e7);
    --re-text: var(--primary-text-color, #1b1f24);
    --re-muted: var(--secondary-text-color, #4a5560);
    --re-accent: var(--primary-color, #0b5cad);
    --re-on-accent: var(--text-primary-color, #ffffff);
    --re-good: var(--success-color, #1e7a46);
    --re-bad: var(--error-color, #b3261e);
    --re-warn: var(--warning-color, #b7791f);
    --re-good-bg: color-mix(in srgb, var(--re-good) 15%, var(--re-card));
    --re-good-text: color-mix(in srgb, var(--re-good) 62%, var(--re-text));
    --re-bad-bg: color-mix(in srgb, var(--re-bad) 13%, var(--re-card));
    --re-bad-text: color-mix(in srgb, var(--re-bad) 68%, var(--re-text));
    --re-warn-bg: color-mix(in srgb, var(--re-warn) 18%, var(--re-card));
    --re-warn-line: color-mix(in srgb, var(--re-warn) 55%, var(--re-card));
    --re-warn-text: color-mix(in srgb, var(--re-warn) 45%, var(--re-text));
    --re-accent-bg: color-mix(in srgb, var(--re-accent) 13%, var(--re-card));
    --re-accent-text: color-mix(in srgb, var(--re-accent) 70%, var(--re-text));
    --re-mono: var(--ha-font-family-code, "Roboto Mono", ui-monospace, "SFMono-Regular", Menlo, monospace);

    display: flex;
    flex-direction: column;
    min-height: 100vh;
    background: var(--re-bg);
    color: var(--re-text);
    font-family: var(--ha-font-family-body, Roboto, system-ui, sans-serif);
    font-size: 15px;
    line-height: 1.45;
    -webkit-font-smoothing: antialiased;
  }
  * {
    box-sizing: border-box;
  }

  .bar {
    position: sticky;
    top: 0;
    z-index: 3;
    display: flex;
    align-items: center;
    gap: 4px;
    height: var(--header-height, 56px);
    padding: 0 12px;
    background: var(--app-header-background-color, var(--re-accent));
    color: var(--app-header-text-color, var(--re-on-accent));
    border-bottom: 1px solid var(--app-header-border-bottom, transparent);
  }
  .bar .mark {
    display: flex;
    padding-left: 6px;
  }
  .bar .name {
    font-size: 20px;
    padding-left: 8px;
  }

  main {
    flex: 1;
    width: 100%;
    max-width: 1080px;
    margin: 0 auto;
    padding: 28px 24px 0;
    display: flex;
    flex-direction: column;
    gap: 18px;
  }
  main.padded {
    padding-bottom: 40px;
  }
  /* Announced regions must exist while empty; they take no room of their own. */
  .live {
    display: contents;
  }
  .head {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .step {
    color: var(--re-muted);
    font-size: 13px;
    letter-spacing: 0.04em;
    text-transform: uppercase;
  }
  h1 {
    margin: 0;
    font-size: 26px;
    font-weight: 700;
    line-height: 1.2;
    text-wrap: balance;
  }
  .mono {
    font-family: var(--re-mono);
    font-size: 13.5px;
    overflow-wrap: anywhere;
  }
  .muted {
    color: var(--re-muted);
  }
  .columns {
    display: flex;
    flex-wrap: wrap;
    gap: 20px;
    align-items: flex-start;
  }
  .card {
    background: var(--re-card);
    border: 1px solid var(--re-line);
    border-radius: 12px;
    min-width: 0;
  }
  .card.form {
    flex: 2 1 420px;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .card.side {
    flex: 1 1 260px;
    overflow: hidden;
  }
  .card-title {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    padding: 12px 16px;
    font-weight: 500;
  }
  .card-title .count {
    color: var(--re-muted);
    font-weight: 400;
    white-space: nowrap;
  }
  .row {
    padding: 12px 16px;
    border-top: 1px solid var(--re-line);
  }

  /* Form */
  .field {
    display: flex;
    flex-direction: column;
    gap: 6px;
    position: relative;
  }
  label.name {
    font-weight: 500;
  }
  input[type="text"] {
    min-height: 44px;
    width: 100%;
    padding: 0 12px;
    border-radius: 8px;
    border: 1px solid color-mix(in srgb, var(--re-muted) 55%, var(--re-card));
    background: var(--re-card);
    color: var(--re-text);
    font: inherit;
  }
  input[type="text"]:focus-visible,
  button:focus-visible,
  a:focus-visible {
    outline: 2px solid var(--re-accent);
    outline-offset: 2px;
  }
  .options {
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    z-index: 2;
    margin: 4px 0 0;
    padding: 4px;
    list-style: none;
    background: var(--re-card);
    border: 1px solid var(--re-line);
    border-radius: 10px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.18);
    max-height: 340px;
    overflow: auto;
  }
  .options button {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 2px;
    width: 100%;
    min-height: 44px;
    padding: 8px 10px;
    border: 0;
    border-radius: 6px;
    background: none;
    color: inherit;
    font: inherit;
    text-align: left;
    cursor: pointer;
  }
  .options button:hover,
  .options button.active {
    background: var(--re-accent-bg);
  }
  .options .empty {
    padding: 12px 10px;
    color: var(--re-muted);
  }
  .picked {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 16px;
    align-items: center;
    justify-content: space-between;
    padding: 10px 12px;
    border-radius: 8px;
    background: var(--re-bg);
    border: 1px solid var(--re-line);
  }
  .picked > div {
    display: flex;
    flex-direction: column;
    gap: 2px;
    min-width: 0;
  }
  .idbox {
    display: flex;
    align-items: stretch;
    border: 2px solid color-mix(in srgb, var(--re-muted) 55%, var(--re-card));
    border-radius: 8px;
    overflow: hidden;
    font-family: var(--re-mono);
  }
  .idbox.ok {
    border-color: var(--re-good);
  }
  .idbox.bad {
    border-color: var(--re-bad);
  }
  .idbox .prefix {
    display: flex;
    align-items: center;
    padding: 0 12px;
    background: var(--re-bg);
    color: var(--re-muted);
    white-space: nowrap;
  }
  .idbox input {
    flex: 1;
    min-width: 0;
    border: 0;
    border-radius: 0;
    font-family: inherit;
  }
  .idbox input:focus-visible {
    outline: none;
  }
  .idbox:focus-within {
    box-shadow: 0 0 0 2px color-mix(in srgb, var(--re-accent) 35%, transparent);
  }
  .hint {
    display: flex;
    align-items: center;
    gap: 6px;
    min-height: 22px;
  }
  .hint.ok {
    color: var(--re-good-text);
  }
  .hint.bad {
    color: var(--re-bad-text);
  }
  .chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .chip {
    min-height: 44px;
    padding: 0 14px;
    border-radius: 999px;
    border: 1px solid color-mix(in srgb, var(--re-muted) 55%, var(--re-card));
    background: var(--re-card);
    color: var(--re-text);
    font-family: var(--re-mono);
    font-size: 14px;
    cursor: pointer;
  }
  .chip.on {
    border-color: var(--re-accent);
    background: var(--re-accent-bg);
    color: var(--re-accent-text);
  }
  .actions {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    justify-content: flex-end;
  }

  /* Buttons */
  .btn {
    min-height: 44px;
    padding: 0 18px;
    border-radius: 8px;
    border: 1px solid color-mix(in srgb, var(--re-muted) 55%, var(--re-card));
    background: var(--re-card);
    color: var(--re-text);
    font: inherit;
    cursor: pointer;
  }
  .btn.primary {
    padding: 0 20px;
    border-color: transparent;
    background: var(--re-accent);
    color: var(--re-on-accent);
    font-weight: 500;
  }
  .btn:disabled {
    opacity: 0.5;
    cursor: default;
  }
  .link {
    padding: 0;
    border: 0;
    background: none;
    color: var(--re-accent);
    font: inherit;
    text-decoration: underline;
    cursor: pointer;
  }
  a {
    color: var(--re-accent);
  }

  /* Preview */
  .rename {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    font-family: var(--re-mono);
    font-size: 14px;
  }
  .tag {
    padding: 4px 10px;
    border-radius: 6px;
    overflow-wrap: anywhere;
  }
  .tag.old,
  .del {
    background: var(--re-bad-bg);
    color: var(--re-bad-text);
  }
  .tag.new,
  .ins {
    background: var(--re-good-bg);
    color: var(--re-good-text);
  }
  .del {
    text-decoration: line-through;
    border-radius: 3px;
    padding: 0 2px;
  }
  .ins {
    border-radius: 3px;
    padding: 0 2px;
    margin-left: 2px;
  }
  .off .del {
    text-decoration: none;
    background: none;
    color: inherit;
    padding: 0;
  }
  .off .ins {
    display: none;
  }
  .pills {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }
  .pill {
    padding: 6px 12px;
    border-radius: 999px;
    background: var(--re-card);
    border: 1px solid var(--re-line);
  }
  .pill.warn {
    background: var(--re-warn-bg);
    border-color: var(--re-warn-line);
    color: var(--re-warn-text);
  }
  .group {
    overflow: hidden;
  }
  .finding {
    display: flex;
    gap: 12px;
    align-items: flex-start;
    padding: 12px 16px;
    border-top: 1px solid var(--re-line);
    cursor: pointer;
  }
  .finding input {
    flex: 0 0 auto;
    width: 20px;
    height: 20px;
    margin: 2px 0 0;
    accent-color: var(--re-accent);
  }
  .finding .body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .badge {
    flex: 0 0 auto;
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 13px;
    white-space: nowrap;
  }
  .badge.certain {
    background: var(--re-good-bg);
    color: var(--re-good-text);
  }
  .badge.likely {
    background: var(--re-accent-bg);
    color: var(--re-accent-text);
  }
  .badge.uncertain {
    background: var(--re-warn-bg);
    color: var(--re-warn-text);
  }
  .more {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 20px;
    padding: 10px 16px;
    border-top: 1px solid var(--re-line);
  }
  .note {
    display: flex;
    gap: 12px;
    padding: 14px 16px;
    border-radius: 12px;
    background: var(--re-warn-bg);
    border: 1px solid var(--re-warn-line);
    color: var(--re-warn-text);
  }
  .note.error {
    background: var(--re-bad-bg);
    border-color: color-mix(in srgb, var(--re-bad) 50%, var(--re-card));
    color: var(--re-bad-text);
  }
  .note.good {
    background: var(--re-good-bg);
    border-color: color-mix(in srgb, var(--re-good) 45%, var(--re-card));
    color: var(--re-good-text);
  }
  .note svg {
    flex: 0 0 auto;
  }
  .note .body {
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .note ul {
    margin: 0;
    padding-left: 18px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .footer {
    position: sticky;
    bottom: 0;
    margin: auto -24px 0;
    padding: 14px 24px;
    background: var(--re-card);
    border-top: 1px solid var(--re-line);
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    align-items: center;
    justify-content: space-between;
  }
  .footer .actions {
    flex: 1 0 auto;
  }

  /* Result */
  .checks {
    flex: 1 1 320px;
    margin: 0;
    padding: 8px 0;
    list-style: none;
  }
  .checks li {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    padding: 10px 16px;
  }
  .checks svg {
    flex: 0 0 auto;
    margin-top: 2px;
  }
  .stack {
    flex: 1 1 320px;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .panel-body {
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .panel-body .actions {
    justify-content: flex-start;
  }

  @media (max-width: 600px) {
    main {
      padding: 20px 16px 0;
    }
    .footer {
      margin: auto -16px 0;
      padding: 12px 16px;
    }
    h1 {
      font-size: 22px;
    }
    .finding {
      flex-wrap: wrap;
    }
    .finding .badge {
      margin-left: 32px;
    }
  }
`;var Je="rename_everywhere",Se=5,Ze=8,Ee=/^(?!_)[a-z0-9_]+(?<!_)$/;function re(o){return o.toLowerCase().replace(/ß/g,"ss").normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^a-z0-9]+/g,"_").replace(/^_+|_+$/g,"")}var Ge="https://buymeacoffee.com/blizzard7987",Ye=d`<svg aria-hidden="true" width="26" height="26" viewBox="0 0 256 256"><g fill="#94A3B8" fill-opacity="0.5"><rect x="18" y="46" width="44" height="44" rx="22"></rect><circle cx="78" cy="68" r="7"></circle><rect x="18" y="114" width="84" height="44" rx="22"></rect><circle cx="118" cy="136" r="7"></circle><rect x="18" y="182" width="60" height="44" rx="22"></rect><circle cx="94" cy="204" r="7"></circle></g><g fill="#10B981"><rect x="94" y="46" width="104" height="44" rx="22"></rect><rect x="134" y="114" width="104" height="44" rx="22"></rect><rect x="110" y="182" width="104" height="44" rx="22"></rect></g><g fill="none" stroke="currentColor" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"><path d="M218 40v56"></path><path d="M206 34h6a6 6 0 0 1 6 6a6 6 0 0 1 6-6h6"></path><path d="M206 102h6a6 6 0 0 0 6-6a6 6 0 0 0 6 6h6"></path></g></svg>`,Xe=d`<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"></path><path d="M13 6l6 6-6 6"></path></svg>`,Te=d`<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--re-good)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5 9-10"></path></svg>`,V=d`<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l9 16H3z"></path><path d="M12 10v4"></path><path d="M12 17h.01"></path></svg>`,_=class extends x{constructor(){super(...arguments);this.narrow=!1;this._view="form";this._busy="";this._error="";this._notice="";this._query="";this._open=!1;this._active=0;this._entityId="";this._objectId="";this._checked={};this._expanded=new Set;this._jobs=[];this._confirmUndo="";this._conflictJob="";this._loaded=!1}get _t(){return ke(this.hass?.locale?.language??this.hass?.language)}shouldUpdate(e){if(e.size===1&&e.has("hass")){let i=e.get("hass");return!i||i.language!==this.hass.language}return!0}updated(){!this._loaded&&this.hass&&(this._loaded=!0,this._loadHistory())}async _action(e,i={}){return(await this.hass.callWS({type:"call_service",domain:Je,service:e,service_data:i,return_response:!0})).response}_fail(e){let i=e;this._error=i?.message??String(e)}async _loadHistory(){try{this._jobs=(await this._action("history")).jobs}catch{this._jobs=[]}}_name(e){return this.hass.states[e]?.attributes.friendly_name??this.hass.entities[e]?.name??e}_place(e){let i=this.hass.entities[e],s=i?.device_id?this.hass.devices[i.device_id]:void 0,n=i?.area_id??s?.area_id;return{area:n&&this.hass.areas[n]?.name||"",device:s?.name_by_user??s?.name??""}}_options(){let e=this._query.trim().toLowerCase().split(/\s+/).filter(Boolean),i=[];for(let r of Object.keys(this.hass.entities)){let l=this._name(r),a=`${l} ${r}`.toLowerCase();e.every(c=>a.includes(c))&&i.push({id:r,name:l})}let s=e[0]??"",n=r=>s&&(r.name.toLowerCase().startsWith(s)||r.id.includes(`.${s}`))?0:1;return i.sort((r,l)=>n(r)-n(l)||r.name.localeCompare(l.name)||r.id.localeCompare(l.id)).slice(0,Ze)}get _domain(){return this._entityId.split(".")[0]??""}get _newId(){return`${this._domain}.${this._objectId}`}_taken(e){return e in this.hass.states||e in this.hass.entities}_check(){let e=this._t;return this._objectId?Ee.test(this._objectId)?this._newId===this._entityId?{ok:!1,text:e("id_same")}:this._taken(this._newId)?{ok:!1,text:e("id_taken")}:{ok:!0,text:e("id_ok")}:{ok:!1,text:e("id_invalid")}:{ok:!1,text:e("id_empty")}}_suggestions(){let{area:e,device:i}=this._place(this._entityId),s=re(this._name(this._entityId)),n=re(e),r=[n&&!s.startsWith(n)?`${n}_${s}`:s,s,n&&i?`${n}_${re(i)}`:""],l=this._entityId.split(".")[1];return[...new Set(r)].filter(a=>a&&a!==l&&Ee.test(a)&&!this._taken(`${this._domain}.${a}`)).slice(0,3)}_pick(e){this._entityId=e.id,this._objectId=e.id.split(".")[1]??"",this._query="",this._open=!1,this._error="",this._notice="",this.updateComplete.then(()=>{let i=this.renderRoot.querySelector("#new-id");i?.focus(),i?.select()})}_unpick(){this._entityId="",this._objectId="",this.updateComplete.then(()=>this.renderRoot.querySelector("#entity")?.focus())}_queryKey(e,i){e.key==="ArrowDown"?(e.preventDefault(),this._open=!0,this._active=Math.min(this._active+1,i.length-1)):e.key==="ArrowUp"?(e.preventDefault(),this._active=Math.max(this._active-1,0)):e.key==="Enter"&&this._open&&i[this._active]?(e.preventDefault(),this._pick(i[this._active])):e.key==="Escape"&&(this._open=!1)}async _search(e){if(e?.preventDefault(),!(this._busy||!this._check().ok)){this._busy="search",this._error="",this._notice="";try{let i=await this._action("preview",{entity_id:this._entityId,new_entity_id:this._newId}),s={};for(let n of i.sources)s[n.name]=new Set(n.findings.filter(r=>r.confidence!=="uncertain").map(r=>r.index));this._preview=i,this._checked=s,this._expanded=new Set,this._view="preview",window.scrollTo({top:0})}catch(i){this._fail(i)}finally{this._busy=""}}}_toggle(e,i,s){let n=new Set(this._checked[e.name]);s?n.add(i.index):n.delete(i.index),this._checked={...this._checked,[e.name]:n}}_toggleAll(e,i){this._checked={...this._checked,[e.name]:new Set(i?e.findings.map(s=>s.index):[])}}_expand(e){let i=new Set(this._expanded);i.has(e.name)?i.delete(e.name):i.add(e.name),this._expanded=i}get _selected(){return Object.values(this._checked).reduce((e,i)=>e+i.size,0)}async _apply(){let e=this._preview;if(this._busy||!e?.ok)return;this._busy="apply",this._error="";let i={},s=!1;for(let n of e.sources){let r=this._checked[n.name]??new Set,l=n.findings.filter(a=>!r.has(a.index)).map(a=>a.index);l.length&&(i[n.name]=l),n.findings.some(a=>a.confidence==="uncertain"&&r.has(a.index))&&(s=!0)}try{this._result=await this._action("apply",{plan_id:e.plan_id,include_uncertain:s,skip:i}),this._view="result",window.scrollTo({top:0}),this._loadHistory()}catch(n){this._fail(n)}finally{this._busy=""}}async _undo(e,i=!1){if(!this._busy){this._busy="undo",this._error="",this._notice="",this._confirmUndo="";try{let s=await this._action("undo",{job_id:e,force:i});this._conflictJob="",this._notice=this._t("undo_done"),s.restart_recommended&&(this._error=this._t("bad_reload",{list:s.reload_failed.join(", ")})),this._restart()}catch(s){this._fail(s),this._conflictJob=s?.translation_key==="undo_conflict"?e:""}finally{this._busy="",this._loadHistory()}}}_restart(){this._view="form",this._preview=void 0,this._result=void 0,this._entityId="",this._objectId="",this._query=""}_another(){this._error="",this._notice="",this._restart()}render(){if(!this.hass)return d``;let e=this._t;return d`
      <header class="bar">
        <ha-menu-button .hass=${this.hass} .narrow=${this.narrow}></ha-menu-button>
        <span class="mark">${Ye}</span>
        <div class="name">${e("title")}</div>
      </header>
      <main class=${this._view==="preview"?"":"padded"}>
        ${this._view==="form"?this._renderForm():this._view==="preview"?this._renderPreview():this._renderResult()}
      </main>
    `}_renderMessages(){let e=this._t;return d`
      <div class="live" aria-live="polite">
        ${this._notice?d`<div class="note good" role="status">
              <div class="body"><span>${this._notice}</span></div>
            </div>`:p}
      </div>
      <div class="live" aria-live="assertive">
        ${this._error?d`<div class="note error" role="alert">
              ${V}
              <div class="body">
                <strong>${e("error_heading")}</strong>
                <span>${this._error}</span>
                ${this._conflictJob?d`<span>${e("undo_force_hint")}</span>
                      <div class="actions" style="justify-content:flex-start">
                        <button
                          type="button"
                          class="btn"
                          ?disabled=${!!this._busy}
                          @click=${()=>this._undo(this._conflictJob,!0)}
                        >
                          ${e("undo_force")}
                        </button>
                      </div>`:p}
              </div>
            </div>`:p}
      </div>
    `}_renderForm(){let e=this._t;return d`
      <div class="head">
        <div class="step">${e("step",{n:1})} · ${e("step_rename")}</div>
        <h1>${e("form_heading")}</h1>
      </div>
      ${this._renderMessages()}
      <div class="columns">
        <form class="card form" @submit=${this._search}>
          ${this._entityId?this._renderPicked():this._renderPicker()}
        </form>
        ${this._renderRecent()}
      </div>
    `}_renderPicker(){let e=this._t,i=this._open?this._options():[];return d`
      <div
        class="field"
        @focusout=${s=>{s.currentTarget.contains(s.relatedTarget)||(this._open=!1)}}
      >
        <label class="name" for="entity">${e("entity")}</label>
        <input
          id="entity"
          type="text"
          autocomplete="off"
          spellcheck="false"
          role="combobox"
          aria-expanded=${this._open?"true":"false"}
          aria-controls="entity-options"
          placeholder=${e("entity_placeholder")}
          .value=${this._query}
          @focus=${()=>this._open=!0}
          @input=${s=>{this._query=s.target.value,this._open=!0,this._active=0}}
          @keydown=${s=>this._queryKey(s,i)}
        />
        ${this._open?d`<ul class="options" id="entity-options" role="listbox">
              ${i.length?i.map((s,n)=>d`<li role="option" aria-selected=${n===this._active?"true":"false"}>
                        <button
                          type="button"
                          tabindex="-1"
                          class=${n===this._active?"active":""}
                          @click=${()=>this._pick(s)}
                        >
                          <span>${s.name}</span>
                          <span class="mono muted">${s.id}</span>
                        </button>
                      </li>`):d`<li class="empty">${e("entity_none")}</li>`}
            </ul>`:p}
      </div>
    `}_renderPicked(){let e=this._t,i=this._name(this._entityId),{area:s,device:n}=this._place(this._entityId),r=this._check(),l=this._suggestions(),a=this._newId===this._entityId;return d`
      <div class="field">
        <span class="name" style="font-weight:500">${e("entity")}</span>
        <div class="picked">
          <div>
            <span>${i}</span>
            <span class="mono muted">${this._entityId}</span>
            ${s||n?d`<span class="muted">${[s,n].filter(Boolean).join(" \xB7 ")}</span>`:p}
          </div>
          <button type="button" class="link" @click=${this._unpick}>${e("entity_change")}</button>
        </div>
      </div>
      <div class="field">
        <label class="name" for="new-id">${e("new_id")}</label>
        <div class="idbox ${a?"":r.ok?"ok":"bad"}">
          <span class="prefix">${this._domain}.</span>
          <input
            id="new-id"
            type="text"
            autocomplete="off"
            autocapitalize="none"
            spellcheck="false"
            aria-describedby="new-id-hint"
            .value=${this._objectId}
            @input=${c=>{this._objectId=c.target.value.trim()}}
          />
        </div>
        <span id="new-id-hint" class="hint ${a?"muted":r.ok?"ok":"bad"}">
          ${r.ok?Te:p} ${a?e("id_empty"):r.text}
        </span>
      </div>
      ${l.length?d`<div class="field">
            <span class="muted">${e("suggestions")}</span>
            <div class="chips">
              ${l.map(c=>d`<button
                    type="button"
                    class="chip ${c===this._objectId?"on":""}"
                    @click=${()=>this._objectId=c}
                  >
                    ${c}
                  </button>`)}
            </div>
          </div>`:p}
      <p class="muted" style="margin:0">${e("keeps_name",{name:i})}</p>
      <div class="actions">
        <button type="submit" class="btn primary" ?disabled=${!r.ok||!!this._busy}>
          ${this._busy==="search"?e("searching"):e("search")}
        </button>
      </div>
    `}_when(e){if(!e.created)return"";let i=new Date(e.created);return Number.isNaN(i.getTime())?"":new Intl.DateTimeFormat(this.hass.locale?.language??this.hass.language,{dateStyle:"medium",timeStyle:"short"}).format(i)}_renderRecent(){let e=this._t,i=this._jobs.slice(0,6);return d`
      <aside class="card side" aria-label=${e("recent")}>
        <div class="card-title"><span>${e("recent")}</span></div>
        ${i.length?i.map(s=>{let n=Object.values(s.renames),r=s.places===1?e("place_1"):e("places_n",{n:s.places});return d`<div class="row" style="display:flex;flex-direction:column;gap:2px">
                <span class="mono">${n[0]??s.job_id}${n.length>1?` +${n.length-1}`:""}</span>
                <span class="muted">
                  ${this._when(s)} · ${r} ·
                  ${s.status==="done"?this._confirmUndo===s.job_id?d`${e("undo_confirm")}
                          <button type="button" class="link" @click=${()=>this._undo(s.job_id)}>
                            ${e("yes")}
                          </button>
                          /
                          <button type="button" class="link" @click=${()=>this._confirmUndo=""}>
                            ${e("no")}
                          </button>`:d`<button
                          type="button"
                          class="link"
                          ?disabled=${!!this._busy}
                          @click=${()=>this._confirmUndo=s.job_id}
                        >
                          ${this._busy==="undo"?e("undoing"):e("undo")}
                        </button>`:e(`status_${s.status}`)}
                </span>
              </div>`}):d`<div class="row muted">${e("recent_none")}</div>`}
      </aside>
    `}_sourceTitle(e){if(e.kind==="file")return e.name;let i=this._t,s=e.name.slice(10),n=this.hass.panels[s]?.title;return`${i("dashboard")} \xB7 ${n||(s==="lovelace"?i("dashboard_default"):s)}`}_findingLabel(e,i){let s=this._t;if(e.kind==="file"){let r=[s("line",{n:i.line??0})];return i.where==="comment"&&r.push(s("where_comment")),i.where==="key"&&r.push(s("where_key")),r.join(" \xB7 ")}let n=[];for(let r of i.path??[])/^\d+$/.test(r)&&n.length?n[n.length-1]+=` ${Number(r)+1}`:n.push(r);return n.slice(-4).join(" \u203A ")+(i.in_key?` \xB7 ${s("where_key")}`:"")}_snippet(e){let i=e.snippet,s=e.offset;if(i.slice(s,s+e.old.length)!==e.old&&(s=i.indexOf(e.old)),s<0)return d`<span class="del">${e.old}</span><span class="ins">${e.new}</span>`;let n=i.slice(0,s),r=i.slice(s+e.old.length);return n.length>70&&(n=`\u2026${n.slice(-70)}`),r.length>70&&(r=`${r.slice(0,70)}\u2026`),d`${n}<span class="del">${e.old}</span><span class="ins">${e.new}</span>${r}`}_problem(e){let i=`problem_${e.code}`;return this._t(i,{id:e.entity_id,detail:e.detail})}_renderGroup(e){if(!e.findings.length)return p;let i=this._t,s=this._checked[e.name]??new Set,n=this._expanded.has(e.name),r=n?e.findings:e.findings.slice(0,Se),l=e.findings.length-Se,a=this._sourceTitle(e);return d`
      <section class="card group" aria-label=${a}>
        <div class="card-title">
          <span class=${e.kind==="file"?"mono":""}>${a}</span>
          <span class="count">
            ${s.size} / ${e.findings.length}
          </span>
        </div>
        ${r.map(c=>{let h=`f-${e.name}-${c.index}`,u=s.has(c.index);return d`<label class="finding ${u?"":"off"}" for=${h}>
            <input
              id=${h}
              type="checkbox"
              .checked=${u}
              @change=${m=>this._toggle(e,c,m.target.checked)}
            />
            <span class="body">
              <span class="muted">${this._findingLabel(e,c)}</span>
              <span class="mono">${this._snippet(c)}</span>
            </span>
            <span class="badge ${c.confidence}">${i(c.confidence)}</span>
          </label>`})}
        <div class="more">
          ${l>0?d`<button type="button" class="link" @click=${()=>this._expand(e)}>
                ${n?i("show_less"):i("show_more",{n:l})}
              </button>`:p}
          <span class="muted">
            <button type="button" class="link" @click=${()=>this._toggleAll(e,!0)}>
              ${i("select_all")}
            </button>
            /
            <button type="button" class="link" @click=${()=>this._toggleAll(e,!1)}>
              ${i("select_none")}
            </button>
          </span>
        </div>
      </section>
    `}_renderPreview(){let e=this._t,i=this._preview,[s,n]=Object.entries(i.renames)[0]??["",""],r=i.summary,l=i.sources.flatMap(h=>h.warnings.map(u=>({source:h,warning:u}))),a=this._selected,c=a===0?e("apply_0"):a===1?e("apply_1"):e("apply_n",{n:a});return d`
      <div class="head">
        <div class="step">${e("step",{n:2})} · ${e("step_preview")}</div>
        <h1>${r.places?e("preview_heading"):e("preview_nothing")}</h1>
        <div class="rename">
          <span class="tag old">${s}</span>
          <span class="muted" style="display:flex">${Xe}</span>
          <span class="tag new">${n}</span>
        </div>
      </div>
      ${this._renderMessages()}
      ${i.problems.length?d`<div class="note error" role="alert">
            ${V}
            <div class="body">
              <strong>${e("problems_heading")}</strong>
              <ul>
                ${i.problems.map(h=>d`<li>${this._problem(h)}</li>`)}
              </ul>
            </div>
          </div>`:p}
      ${r.places?d`<div class="pills">
            <span class="pill"><strong>${r.places}</strong> ${e("pill_places")}</span>
            <span class="pill"
              ><strong>${i.sources.filter(h=>h.findings.length).length}</strong>
              ${e("pill_sources")}</span
            >
            ${r.uncertain?d`<span class="pill"
                  ><strong>${r.uncertain}</strong> ${e("pill_uncertain")}</span
                >`:p}
            ${r.warnings?d`<span class="pill warn"
                  >${r.warnings===1?e("pill_manual_1"):e("pill_manual_n",{n:r.warnings})}</span
                >`:p}
          </div>`:d`<p class="muted" style="margin:0">${e("nothing_text")}</p>`}
      ${i.sources.map(h=>this._renderGroup(h))}
      ${l.length?d`<div class="note" role="note">
            ${V}
            <div class="body">
              <strong>${e("manual_heading")}</strong>
              <span>${e("manual_text")}</span>
              <ul>
                ${l.map(({source:h,warning:u})=>d`<li>
                      ${this._sourceTitle(h)}, ${e("line",{n:u.line})}<br />
                      <span class="mono">${u.snippet}</span>
                    </li>`)}
              </ul>
            </div>
          </div>`:p}
      ${i.dashboards_readable?p:d`<p class="muted" style="margin:0">${e("dashboards_unreadable")}</p>`}
      ${i.skipped_files.length?d`<p class="muted" style="margin:0">
            ${e("skipped_files",{files:i.skipped_files.join(", ")})}
          </p>`:p}
      <div class="footer">
        <span class="muted">${e("footer_hint")}</span>
        <span class="actions">
          <button
            type="button"
            class="btn"
            ?disabled=${!!this._busy}
            @click=${()=>{this._view="form",this._error=""}}
          >
            ${e("back")}
          </button>
          <button
            type="button"
            class="btn primary"
            ?disabled=${!i.ok||!!this._busy}
            @click=${this._apply}
          >
            ${this._busy==="apply"?e("applying"):c}
          </button>
        </span>
      </div>
    `}_renderResult(){let e=this._t,i=this._result,s=i.places_changed,n=Object.values(this._preview?.renames??{}),r=i.places_left+i.warnings,l=[];if(i.files_changed.length||i.dashboards_changed.length){l.push({ok:!0,text:e("ok_backup")});let a=i.files_changed.length,c=i.dashboards_changed.length,h=[a?a===1?e("files_1"):e("files_n",{n:a}):"",c?c===1?e("dashboards_1"):e("dashboards_n",{n:c}):""].filter(Boolean);l.push({ok:!0,text:e("ok_changed",{what:h.join(e("and"))})})}return i.files_changed.length&&l.push({ok:!0,text:e("ok_config")}),i.entities_renamed.length&&l.push({ok:!0,text:e("ok_renamed")}),i.reload==="ok"&&l.push({ok:!0,text:e("ok_reload")}),i.reload==="failed"&&l.push({ok:!1,text:e("bad_reload",{list:i.reload_failed.join(", ")})}),i.verified===!0?l.push({ok:!0,text:i.places_left?e("ok_verified_left"):e("ok_verified_none")}):i.verified===!1&&l.push({ok:!1,text:e("bad_verified",{n:i.places_left})}),d`
      <div class="head">
        <div class="step">${e("step",{n:3})} · ${e("step_done")}</div>
        <h1>
          ${s===0?e("done_0"):s===1?e("done_1"):e("done_n",{n:s})}
        </h1>
        <span class="mono" style="color:var(--re-good-text)">${n.join(", ")}</span>
      </div>
      ${this._renderMessages()}
      <div class="columns">
        <ul class="card checks">
          ${l.map(a=>d`<li style=${a.ok?"":"color:var(--re-warn-text)"}>
                ${a.ok?Te:V}<span>${a.text}</span>
              </li>`)}
        </ul>
        <div class="stack">
          ${r?d`<div class="note" role="note">
                <div class="body">
                  <strong
                    >${r===1?e("left_heading_1"):e("left_heading_n",{n:r})}</strong
                  >
                  <span>${e("left_text")}</span>
                  ${this._renderLeft()}
                </div>
              </div>`:p}
          <div class="card panel-body">
            <span>${e("undo_text")}</span>
            <div class="actions">
              <button
                type="button"
                class="btn"
                ?disabled=${!!this._busy}
                @click=${()=>this._undo(i.job_id)}
              >
                ${this._busy==="undo"?e("undoing"):e("undo")}
              </button>
              <button type="button" class="btn primary" @click=${this._another}>
                ${e("another")}
              </button>
            </div>
          </div>
          <span class="muted">
            ${e("coffee_text")}
            <a href=${Ge} target="_blank" rel="noopener noreferrer">${e("coffee_link")}</a>
          </span>
        </div>
      </div>
    `}_renderLeft(){let e=this._preview;if(!e)return p;let i=this._t,s=[];for(let n of e.sources){let r=this._checked[n.name]??new Set;for(let l of n.findings)r.has(l.index)||s.push(d`<li>
              ${this._sourceTitle(n)}, ${this._findingLabel(n,l)}
            </li>`);for(let l of n.warnings)s.push(d`<li>
            ${this._sourceTitle(n)}, ${i("line",{n:l.line})}<br />
            <span class="mono">${l.snippet}</span>
          </li>`)}return s.length?d`<ul>${s.slice(0,12)}</ul>`:p}};_.styles=Ae,g([O({attribute:!1})],_.prototype,"hass",2),g([O({type:Boolean,reflect:!0})],_.prototype,"narrow",2),g([f()],_.prototype,"_view",2),g([f()],_.prototype,"_busy",2),g([f()],_.prototype,"_error",2),g([f()],_.prototype,"_notice",2),g([f()],_.prototype,"_query",2),g([f()],_.prototype,"_open",2),g([f()],_.prototype,"_active",2),g([f()],_.prototype,"_entityId",2),g([f()],_.prototype,"_objectId",2),g([f()],_.prototype,"_preview",2),g([f()],_.prototype,"_checked",2),g([f()],_.prototype,"_expanded",2),g([f()],_.prototype,"_result",2),g([f()],_.prototype,"_jobs",2),g([f()],_.prototype,"_confirmUndo",2),g([f()],_.prototype,"_conflictJob",2),_=g([we("rename-everywhere-panel")],_);export{_ as RenameEverywherePanel};
